import {
  useEffect,
  useRef,
  useState,
  type ChangeEvent,
  type FormEvent,
} from 'react';
import { MarkdownRenderer } from './components/MarkdownRenderer';
import type {
  ChatMessage,
  GroundingSource,
  ImageAttachment,
} from './types';

// SpeechRecognition type polyfill for browser compatibility
interface BrowserSpeechRecognitionEvent {
  resultIndex: number;
  results: {
    length: number;
    [index: number]: {
      isFinal: boolean;
      [index: number]: {
        transcript: string;
      };
    };
  };
}

interface BrowserSpeechRecognitionInstance {
  continuous: boolean;
  interimResults: boolean;
  lang: string;
  start: () => void;
  stop: () => void;
  abort: () => void;
  onresult: ((event: BrowserSpeechRecognitionEvent) => void) | null;
  onerror: (() => void) | null;
  onend: (() => void) | null;
}

interface BrowserSpeechRecognitionConstructor {
  new (): BrowserSpeechRecognitionInstance;
}

function getSpeechRecognition(): BrowserSpeechRecognitionConstructor | null {
  if (typeof window === 'undefined') return null;
  const win = window as unknown as {
    SpeechRecognition?: BrowserSpeechRecognitionConstructor;
    webkitSpeechRecognition?: BrowserSpeechRecognitionConstructor;
  };
  return win.SpeechRecognition || win.webkitSpeechRecognition || null;
}

function readFileAsAttachment(file: File): Promise<ImageAttachment> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const result = reader.result;
      if (typeof result !== 'string') {
        reject(new Error('Could not read file.'));
        return;
      }
      const commaIndex = result.indexOf(',');
      const base64Data = commaIndex >= 0 ? result.slice(commaIndex + 1) : result;
      resolve({
        data: base64Data,
        mimeType: file.type || 'image/png',
        previewUrl: result,
        name: file.name,
      });
    };
    reader.onerror = () => reject(new Error('Failed to read image file.'));
    reader.readAsDataURL(file);
  });
}

function getFriendlyErrorMessage(code?: string, rawError?: string): string {
  const lower = (rawError ?? '').toLowerCase();
  if (code === 'ALL_GEMINI_KEYS_EXHAUSTED') {
    return 'ALIA AI is temporarily experiencing high demand.\n\nPlease wait a moment and try again.';
  }
  if (
    code === 'RATE_LIMITED' ||
    lower.includes('429') ||
    lower.includes('resource_exhausted') ||
    lower.includes('quota')
  ) {
    return 'ALIA AI is temporarily busy.\n\nPlease try again shortly.';
  }
  if (
    code === 'NETWORK_ERROR' ||
    lower.includes('network') ||
    lower.includes('connection')
  ) {
    return "ALIA AI couldn't connect to the service.\n\nPlease check your internet connection and try again.";
  }
  return "ALIA AI couldn't complete that request right now.\n\nPlease try again.";
}

// Action suggestions like in the ChatGPT mobile interface
const ACTION_SUGGESTIONS = [
  {
    icon: (
      <svg
        className="h-5 w-5 text-[#94A3B8]"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.8"
        strokeLinecap="round"
        strokeLinejoin="round"
      >
        <rect x="3" y="3" width="18" height="18" rx="2" ry="2" />
        <circle cx="8.5" cy="8.5" r="1.5" />
        <polyline points="21 15 16 10 5 21" />
      </svg>
    ),
    label: 'Create an image or sticker',
    prompt: 'Create a detailed, creative visual prompt description for a futuristic robotic companion.',
  },
  {
    icon: (
      <svg
        className="h-5 w-5 text-[#94A3B8]"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.8"
        strokeLinecap="round"
        strokeLinejoin="round"
      >
        <path d="M12 20h9" />
        <path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z" />
      </svg>
    ),
    label: 'Write or edit',
    prompt: 'Help me write and refine a crisp, engaging introduction for a technology article.',
  },
  {
    icon: (
      <svg
        className="h-5 w-5 text-[#94A3B8]"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.8"
        strokeLinecap="round"
        strokeLinejoin="round"
      >
        <polyline points="16 18 22 12 16 6" />
        <polyline points="8 6 2 12 8 18" />
      </svg>
    ),
    label: 'Code review or debug',
    prompt: 'What are best practices for building real-time streaming APIs with clean error handling?',
  },
];

export function App() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [promptText, setPromptText] = useState('');
  const [pendingImage, setPendingImage] = useState<ImageAttachment | null>(null);
  const [useSearch, setUseSearch] = useState(true);
  const [isStreaming, setIsStreaming] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [attachMenuOpen, setAttachMenuOpen] = useState(false);

  // Voice & productivity states
  const [isListening, setIsListening] = useState(false);
  const [speakingMessageId, setSpeakingMessageId] = useState<string | null>(null);
  const [copiedMessageId, setCopiedMessageId] = useState<string | null>(null);

  const attachMenuRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const textInputRef = useRef<HTMLInputElement>(null);
  const recognitionRef = useRef<BrowserSpeechRecognitionInstance | null>(null);

  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (
        attachMenuRef.current &&
        !attachMenuRef.current.contains(event.target as Node)
      ) {
        setAttachMenuOpen(false);
      }
    };
    if (attachMenuOpen) {
      document.addEventListener('mousedown', handleClickOutside);
    }
    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, [attachMenuOpen]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isStreaming]);

  // Clean up speech synthesis & recognition on unmount
  useEffect(() => {
    return () => {
      if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
        window.speechSynthesis.cancel();
      }
      if (recognitionRef.current) {
        recognitionRef.current.abort();
      }
    };
  }, []);

  const handleNewChat = () => {
    if (isStreaming) return;
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
    setSpeakingMessageId(null);
    setMessages([]);
    setPendingImage(null);
    setPromptText('');
    setAttachMenuOpen(false);
    setSidebarOpen(false);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  const handleFileChange = async (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;
    try {
      const attachment = await readFileAsAttachment(file);
      setPendingImage(attachment);
      setAttachMenuOpen(false);
    } catch {
      // Ignore unreadable file selection
    } finally {
      event.target.value = '';
    }
  };

  // Voice dictation toggle
  const toggleListening = () => {
    const SpeechRecognitionAPI = getSpeechRecognition();
    if (!SpeechRecognitionAPI) {
      alert('Voice dictation is not supported in this browser. Please use Chrome, Edge, or Safari.');
      return;
    }

    if (isListening) {
      recognitionRef.current?.stop();
      setIsListening(false);
      return;
    }

    try {
      const recognition = new SpeechRecognitionAPI();
      recognition.continuous = false;
      recognition.interimResults = true;
      recognition.lang = 'en-US';

      recognition.onresult = (event: BrowserSpeechRecognitionEvent) => {
        let transcript = '';
        for (let i = event.resultIndex; i < event.results.length; ++i) {
          transcript += event.results[i][0].transcript;
        }
        if (transcript.trim()) {
          setPromptText((prev) => (prev ? `${prev} ${transcript}`.trim() : transcript.trim()));
        }
      };

      recognition.onerror = () => {
        setIsListening(false);
      };

      recognition.onend = () => {
        setIsListening(false);
      };

      recognitionRef.current = recognition;
      recognition.start();
      setIsListening(true);
    } catch {
      setIsListening(false);
    }
  };

  // Text-to-speech read aloud toggle
  const toggleSpeakMessage = (messageId: string, content: string) => {
    if (typeof window === 'undefined' || !('speechSynthesis' in window)) {
      alert('Text-to-speech is not supported in this browser.');
      return;
    }

    if (speakingMessageId === messageId) {
      window.speechSynthesis.cancel();
      setSpeakingMessageId(null);
      return;
    }

    window.speechSynthesis.cancel();

    const cleanText = content
      .replace(/```[\s\S]*?```/g, ' [code block omitted] ')
      .replace(/`([^`]+)`/g, '$1')
      .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')
      .replace(/[#*_~]/g, '')
      .trim();

    if (!cleanText) return;

    const utterance = new SpeechSynthesisUtterance(cleanText);
    const voices = window.speechSynthesis.getVoices();
    const englishVoice =
      voices.find(
        (v) =>
          v.lang.startsWith('en') &&
          (v.name.includes('Natural') ||
            v.name.includes('Google') ||
            v.name.includes('Premium')),
      ) || voices.find((v) => v.lang.startsWith('en'));

    if (englishVoice) {
      utterance.voice = englishVoice;
    }

    utterance.onend = () => setSpeakingMessageId(null);
    utterance.onerror = () => setSpeakingMessageId(null);

    window.speechSynthesis.speak(utterance);
    setSpeakingMessageId(messageId);
  };

  const handleCopyMessage = async (messageId: string, content: string) => {
    try {
      await navigator.clipboard.writeText(content);
      setCopiedMessageId(messageId);
      setTimeout(() => setCopiedMessageId(null), 2000);
    } catch {
      // Ignore
    }
  };

  const handleSendPrompt = async (textToSend: string) => {
    const prompt = textToSend.trim();
    if (!prompt || isStreaming) return;

    if (isListening) {
      recognitionRef.current?.stop();
      setIsListening(false);
    }

    const imageToShow = pendingImage;
    const userMessage: ChatMessage = {
      id: `user-${Date.now()}`,
      role: 'user',
      content: prompt,
      ...(imageToShow ? { image: imageToShow } : {}),
    };

    const assistantId = `assistant-${Date.now()}`;
    const updatedMessages = [...messages, userMessage];

    setMessages([
      ...updatedMessages,
      {
        id: assistantId,
        role: 'assistant',
        content: '',
      },
    ]);
    setPromptText('');
    setPendingImage(null);
    setAttachMenuOpen(false);
    setIsStreaming(true);

    try {
      const payloadMessages = updatedMessages.map((msg) => ({
        role: msg.role,
        content: msg.content,
        ...(msg.image
          ? {
              image: {
                data: msg.image.data,
                mimeType: msg.image.mimeType,
              },
            }
          : {}),
      }));

      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          messages: payloadMessages,
          useSearch,
        }),
      });

      if (!response.ok) {
        let errorData: { error?: string; code?: string } = {};
        try {
          errorData = (await response.json()) as {
            error?: string;
            code?: string;
          };
        } catch {
          // Response body was not JSON
        }
        const friendly = getFriendlyErrorMessage(
          errorData.code,
          errorData.error,
        );
        const detail = errorData.error
          ? `HTTP ${response.status}: ${errorData.error}`
          : `HTTP ${response.status}`;

        setMessages((prev) =>
          prev.map((m) =>
            m.id === assistantId
              ? { ...m, content: friendly, technicalDetails: detail }
              : m,
          ),
        );
        return;
      }

      const reader = response.body?.getReader();
      if (!reader) {
        throw new Error('Response stream unavailable');
      }

      const decoder = new TextDecoder();
      let buffer = '';
      let fullResponse = '';
      let sources: GroundingSource[] | undefined;

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const events = buffer.split('\n\n');
        buffer = events.pop() ?? '';

        for (const rawEvent of events) {
          const line = rawEvent
            .split('\n')
            .find((l) => l.startsWith('data: '));
          if (!line) continue;

          const jsonText = line.slice(6).trim();
          if (!jsonText) continue;

          const parsed = JSON.parse(jsonText) as {
            text?: string;
            sources?: GroundingSource[];
            done?: boolean;
            error?: string;
            code?: string;
            detail?: string;
          };

          if (parsed.error) {
            const friendly = getFriendlyErrorMessage(parsed.code, parsed.error);
            setMessages((prev) =>
              prev.map((m) =>
                m.id === assistantId
                  ? {
                      ...m,
                      content: friendly,
                      technicalDetails: parsed.detail ?? parsed.error,
                    }
                  : m,
              ),
            );
            return;
          }

          if (parsed.text) {
            fullResponse += parsed.text;
            setMessages((prev) =>
              prev.map((m) =>
                m.id === assistantId ? { ...m, content: fullResponse } : m,
              ),
            );
          }

          if (parsed.sources && parsed.sources.length > 0) {
            sources = parsed.sources;
          }
        }
      }

      setMessages((prev) =>
        prev.map((m) =>
          m.id === assistantId
            ? {
                ...m,
                content:
                  fullResponse ||
                  "ALIA AI couldn't complete that request right now.\n\nPlease try again.",
                ...(sources ? { sources } : {}),
              }
            : m,
        ),
      );
    } catch (error) {
      const errorMessage =
        error instanceof Error ? error.message : String(error);
      const friendly = getFriendlyErrorMessage(undefined, errorMessage);
      const detail =
        error instanceof Error
          ? `${error.name}: ${error.message}`
          : errorMessage;

      setMessages((prev) =>
        prev.map((m) =>
          m.id === assistantId
            ? { ...m, content: friendly, technicalDetails: detail }
            : m,
        ),
      );
    } finally {
      setIsStreaming(false);
      textInputRef.current?.focus();
    }
  };

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    handleSendPrompt(promptText);
  };

  // If user clicks the blue sound wave button with no text, read aloud latest assistant or trigger dictation
  const handleVoiceWaveButtonClick = () => {
    if (messages.length > 0) {
      const lastAssistant = [...messages].reverse().find((m) => m.role === 'assistant' && m.content);
      if (lastAssistant) {
        toggleSpeakMessage(lastAssistant.id, lastAssistant.content);
        return;
      }
    }
    toggleListening();
  };

  return (
    <div className="flex min-h-screen w-full bg-[#000000] text-[#FFFFFF] font-sans">
      {/* Mobile Drawer Backdrop */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-40 bg-black/70 backdrop-blur-sm"
          onClick={() => setSidebarOpen(false)}
          aria-hidden="true"
        />
      )}

      {/* SIDEBAR DRAWER (ChatGPT style) */}
      <aside
        className={`fixed inset-y-0 left-0 z-50 flex w-[280px] shrink-0 flex-col bg-[#121316] border-r border-white/5 p-4 transition-transform duration-200 ease-[cubic-bezier(0.16,1,0.3,1)] ${
          sidebarOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
        aria-label="ALIA AI Sidebar"
      >
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-2.5">
            <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-[#2563EB] text-xs font-bold text-white">
              A
            </span>
            <span className="text-lg font-bold tracking-tight text-white">
              ALIA AI
            </span>
          </div>
          <button
            type="button"
            onClick={() => setSidebarOpen(false)}
            className="flex h-9 w-9 items-center justify-center rounded-full text-white/60 hover:bg-white/10 hover:text-white transition-colors cursor-pointer"
            aria-label="Close menu"
          >
            <svg
              className="h-5 w-5"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            >
              <path d="M15 18l-6-6 6-6" />
            </svg>
          </button>
        </div>

        <button
          type="button"
          onClick={handleNewChat}
          disabled={isStreaming}
          className="flex w-full min-h-[42px] items-center gap-3 rounded-full bg-white/5 hover:bg-white/10 px-4 py-2 text-sm font-medium text-white transition-colors cursor-pointer border border-white/5"
        >
          <svg
            className="h-4 w-4 text-white/80"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
          >
            <path d="M12 5v14M5 12h14" />
          </svg>
          <span>New Chat</span>
        </button>

        <hr className="my-4 border-white/5" />

        <div className="flex-1 overflow-y-auto space-y-1">
          <div className="px-2 text-xs font-medium text-white/40 uppercase tracking-wider mb-2">
            Recent
          </div>
          {messages.length > 0 ? (
            <div className="px-3 py-2 text-xs text-white/70 truncate rounded-lg bg-white/5">
              {messages[0].content}
            </div>
          ) : (
            <div className="px-3 py-2 text-xs text-white/30 italic">
              No recent conversations
            </div>
          )}
        </div>

        <div className="mt-auto pt-3 border-t border-white/5 text-[11.5px] leading-relaxed text-white/40">
          <p className="font-semibold text-white/70">ALIA AI Assistant</p>
          <p>Powered by Gemini. Verify important information.</p>
        </div>
      </aside>

      {/* MAIN VIEWPORT */}
      <div className="flex min-h-screen flex-1 flex-col min-w-0 bg-[#000000]">
        {/* TOP BAR: Hamburger + ALIA AI in top-left, New Chat bubble in top-right */}
        <header className="sticky top-0 z-30 flex h-14 items-center justify-between px-4 bg-[#000000]">
          {/* Top Left: Hamburger menu + "ALIA AI" wordmark */}
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setSidebarOpen(true)}
              className="flex h-10 w-10 items-center justify-center rounded-full bg-[#1F2024] text-white/80 hover:bg-[#2A2B30] hover:text-white transition-colors cursor-pointer"
              aria-label="Open sidebar"
              title="Open sidebar"
            >
              <svg
                className="h-5 w-5"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              >
                <line x1="3" y1="12" x2="21" y2="12" />
                <line x1="3" y1="6" x2="21" y2="6" />
                <line x1="3" y1="18" x2="21" y2="18" />
              </svg>
            </button>

            {/* Requested: In the left up corner put ALIA AI */}
            <span className="text-lg font-bold tracking-tight text-white select-none">
              ALIA AI
            </span>
          </div>

          {/* Top Right: New Chat / Bubble Icon button */}
          <button
            type="button"
            onClick={handleNewChat}
            disabled={isStreaming}
            className="flex h-10 w-10 items-center justify-center rounded-full bg-[#1F2024] text-white/80 hover:bg-[#2A2B30] hover:text-white transition-colors cursor-pointer"
            aria-label="New chat"
            title="Start new chat"
          >
            <svg
              className="h-5 w-5"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="1.8"
              strokeLinecap="round"
              strokeLinejoin="round"
            >
              <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
            </svg>
          </button>
        </header>

        {/* CENTER CONTENT */}
        <main className="mx-auto flex w-full max-w-[760px] flex-1 flex-col px-4 pt-2 pb-24">
          {/* ZERO STATE (when messages empty): Pitch dark clean void with vertical suggestions right above pill */}
          {messages.length === 0 && (
            <div className="flex flex-1 flex-col justify-end pb-3">
              {/* Vertical Action suggestions directly above composer (like ChatGPT screenshot) */}
              <div className="w-full space-y-1 mb-2">
                {ACTION_SUGGESTIONS.map((item) => (
                  <button
                    key={item.label}
                    type="button"
                    onClick={() => handleSendPrompt(item.prompt)}
                    className="flex w-full items-center gap-3.5 px-3.5 py-3 rounded-xl hover:bg-white/5 transition-colors text-left group cursor-pointer"
                  >
                    <div className="flex h-6 w-6 shrink-0 items-center justify-center text-white/60 group-hover:text-white transition-colors">
                      {item.icon}
                    </div>
                    <span className="text-[14.5px] font-medium text-white/90 group-hover:text-white transition-colors">
                      {item.label}
                    </span>
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* CHAT THREAD (when messages exist) */}
          {messages.length > 0 && (
            <div className="flex-1 space-y-5 pb-6">
              {messages.map((message, index) => {
                const isLastAssistant =
                  isStreaming &&
                  index === messages.length - 1 &&
                  message.role === 'assistant';
                const displayContent = isLastAssistant
                  ? `${message.content}▌`
                  : message.content;

                const isUser = message.role === 'user';
                const isSpeakingThis = speakingMessageId === message.id;
                const isCopiedThis = copiedMessageId === message.id;

                return (
                  <div
                    key={message.id}
                    className={`flex flex-col ${isUser ? 'items-end' : 'items-start'} w-full`}
                  >
                    <div
                      className={`max-w-[88%] sm:max-w-[82%] rounded-2xl px-4 py-3 ${
                        isUser
                          ? 'bg-[#212328] text-white rounded-br-sm'
                          : 'bg-transparent text-white px-1 sm:px-2'
                      }`}
                    >
                      {message.image && (
                        <img
                          src={message.image.previewUrl}
                          alt={message.image.name || 'Uploaded image'}
                          referrerPolicy="no-referrer"
                          className="max-w-full sm:max-w-[360px] h-auto rounded-xl object-contain mb-2 border border-white/10"
                        />
                      )}

                      {displayContent ? (
                        <MarkdownRenderer content={displayContent} />
                      ) : (
                        isLastAssistant && (
                          <p className="text-[16px] leading-[1.7] text-[#3B82F6]">
                            ▌
                          </p>
                        )
                      )}

                      {/* Assistant actions: Speak & Copy */}
                      {!isUser && message.content && (
                        <div className="flex items-center gap-2 pt-2 mt-1">
                          <button
                            type="button"
                            onClick={() => toggleSpeakMessage(message.id, message.content)}
                            className={`p-1.5 rounded-lg text-xs transition-colors cursor-pointer ${
                              isSpeakingThis
                                ? 'bg-[#2563EB]/25 text-[#60A5FA]'
                                : 'text-white/40 hover:text-white/80 hover:bg-white/5'
                            }`}
                            title={isSpeakingThis ? 'Stop speaking' : 'Read aloud'}
                          >
                            {isSpeakingThis ? (
                              <svg
                                className="h-4 w-4 animate-pulse text-[#60A5FA]"
                                viewBox="0 0 24 24"
                                fill="currentColor"
                              >
                                <rect x="6" y="4" width="4" height="16" rx="1" />
                                <rect x="14" y="4" width="4" height="16" rx="1" />
                              </svg>
                            ) : (
                              <svg
                                className="h-4 w-4"
                                viewBox="0 0 24 24"
                                fill="none"
                                stroke="currentColor"
                                strokeWidth="2"
                                strokeLinecap="round"
                                strokeLinejoin="round"
                              >
                                <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5" />
                                <path d="M19.07 4.93a10 10 0 0 1 0 14.14M15.54 8.46a5 5 0 0 1 0 7.07" />
                              </svg>
                            )}
                          </button>

                          <button
                            type="button"
                            onClick={() => handleCopyMessage(message.id, message.content)}
                            className="p-1.5 rounded-lg text-xs text-white/40 hover:text-white/80 hover:bg-white/5 transition-colors cursor-pointer"
                            title="Copy response"
                          >
                            {isCopiedThis ? (
                              <svg
                                className="h-4 w-4 text-emerald-400"
                                viewBox="0 0 24 24"
                                fill="none"
                                stroke="currentColor"
                                strokeWidth="2.5"
                                strokeLinecap="round"
                                strokeLinejoin="round"
                              >
                                <path d="M20 6L9 17l-5-5" />
                              </svg>
                            ) : (
                              <svg
                                className="h-4 w-4"
                                viewBox="0 0 24 24"
                                fill="none"
                                stroke="currentColor"
                                strokeWidth="2"
                                strokeLinecap="round"
                                strokeLinejoin="round"
                              >
                                <rect x="9" y="9" width="13" height="13" rx="2" ry="2" />
                                <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1" />
                              </svg>
                            )}
                          </button>
                        </div>
                      )}

                      {message.sources && message.sources.length > 0 && (
                        <div className="border-t border-white/5 pt-2 mt-2">
                          <details className="text-xs text-white/50">
                            <summary className="cursor-pointer font-medium hover:text-white/80 transition-colors">
                              Sources ({message.sources.length})
                            </summary>
                            <ul className="mt-1.5 space-y-1 pl-4 list-disc">
                              {message.sources.map((src) => (
                                <li key={src.uri}>
                                  <a
                                    href={src.uri}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="text-[#60A5FA] hover:underline break-all"
                                  >
                                    {src.title}
                                  </a>
                                </li>
                              ))}
                            </ul>
                          </details>
                        </div>
                      )}

                      {message.technicalDetails && (
                        <details className="rounded-lg border border-white/10 bg-[#121316] px-3 py-2 text-xs text-white/60 mt-2">
                          <summary className="cursor-pointer font-medium text-white/80">
                            Technical details
                          </summary>
                          <pre className="mt-2 overflow-x-auto font-mono text-xs text-white/80">
                            <code>{message.technicalDetails}</code>
                          </pre>
                        </details>
                      )}
                    </div>
                  </div>
                );
              })}
              <div ref={messagesEndRef} />
            </div>
          )}
        </main>

        {/* FLOATING CHATGPT CAPSULE COMPOSER DOCK */}
        <div className="fixed bottom-0 inset-x-0 z-30 pb-4 pt-2 px-3 sm:px-4 bg-gradient-to-t from-[#000000] via-[#000000]/90 to-transparent pointer-events-none">
          <div className="mx-auto w-full max-w-[760px] pointer-events-auto">
            {pendingImage && (
              <div className="mb-2 flex items-center justify-between gap-3 rounded-full border border-white/10 bg-[#1F2024] px-4 py-1.5">
                <div className="flex min-w-0 items-center gap-2">
                  <img
                    src={pendingImage.previewUrl}
                    alt={pendingImage.name || 'Attached image'}
                    referrerPolicy="no-referrer"
                    className="h-6 w-6 shrink-0 rounded-full object-cover"
                  />
                  <span className="truncate text-xs text-white/80">
                    Image attached — will send with message
                  </span>
                </div>
                <button
                  type="button"
                  onClick={() => setPendingImage(null)}
                  className="shrink-0 text-xs text-white/60 hover:text-white cursor-pointer"
                >
                  Remove
                </button>
              </div>
            )}

            {/* The signature ChatGPT pill */}
            <form
              onSubmit={handleSubmit}
              className="flex w-full items-center gap-1 sm:gap-2 rounded-[32px] bg-[#212328] px-3 py-1.5 sm:py-2 border border-white/5 shadow-2xl"
            >
              {/* Left "+" attachment popover button */}
              <div className="relative shrink-0" ref={attachMenuRef}>
                <button
                  type="button"
                  onClick={() => setAttachMenuOpen((prev) => !prev)}
                  className="flex h-9 w-9 items-center justify-center rounded-full text-white/70 hover:bg-white/10 hover:text-white transition-colors cursor-pointer"
                  aria-label="Add attachments or web search"
                >
                  <svg
                    className="h-5 w-5"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="2"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                  >
                    <path d="M12 5v14M5 12h14" />
                  </svg>
                </button>

                {attachMenuOpen && (
                  <div className="absolute bottom-full left-0 z-50 mb-3 w-72 rounded-2xl border border-white/10 bg-[#1F2024] p-4 shadow-2xl">
                    <div className="text-[14px] font-semibold text-white">
                      Add photos &amp; files
                    </div>
                    <div className="mt-0.5 mb-2.5 text-xs text-white/50">
                      Upload PNG or JPG
                    </div>

                    <input
                      ref={fileInputRef}
                      type="file"
                      accept=".png,.jpg,.jpeg,image/png,image/jpeg"
                      onChange={handleFileChange}
                      className="hidden"
                    />
                    <button
                      type="button"
                      onClick={() => fileInputRef.current?.click()}
                      className="w-full rounded-xl border border-dashed border-white/20 bg-white/5 px-3 py-2 text-left text-xs text-white/80 hover:bg-white/10 cursor-pointer"
                    >
                      Browse file...
                    </button>

                    <hr className="my-3 border-white/10" />

                    <div className="flex items-center justify-between gap-3">
                      <div>
                        <div className="text-[13px] font-medium text-white">
                          Web search
                        </div>
                        <div className="text-[11px] text-white/50">
                          Search current information
                        </div>
                      </div>
                      <button
                        type="button"
                        role="switch"
                        aria-checked={useSearch}
                        onClick={() => setUseSearch((prev) => !prev)}
                        className={`relative inline-flex h-6 w-11 shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ${
                          useSearch ? 'bg-[#2563EB]' : 'bg-white/20'
                        }`}
                      >
                        <span
                          className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow transition duration-200 ${
                            useSearch ? 'translate-x-5' : 'translate-x-0'
                          }`}
                        />
                      </button>
                    </div>
                  </div>
                )}
              </div>

              {/* Text Input (Ask ALIA AI...) */}
              <input
                ref={textInputRef}
                type="text"
                value={promptText}
                onChange={(e) => setPromptText(e.target.value)}
                placeholder={isListening ? 'Listening...' : 'Ask ALIA AI'}
                aria-label="Ask ALIA AI"
                disabled={isStreaming}
                className="min-w-0 flex-1 bg-transparent px-2 py-1.5 text-[15px] sm:text-[16px] text-white placeholder-white/40 focus:outline-none disabled:opacity-50"
              />

              {/* Microphone icon button */}
              <button
                type="button"
                onClick={toggleListening}
                disabled={isStreaming}
                title={isListening ? 'Stop listening' : 'Dictate with voice'}
                className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-full transition-all cursor-pointer ${
                  isListening
                    ? 'bg-[#2563EB] text-white animate-pulse'
                    : 'text-white/70 hover:bg-white/10 hover:text-white'
                }`}
              >
                <svg
                  className="h-5 w-5"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                >
                  <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z" />
                  <path d="M19 10v2a7 7 0 0 1-14 0v-2" />
                  <line x1="12" y1="19" x2="12" y2="23" />
                  <line x1="8" y1="23" x2="16" y2="23" />
                </svg>
              </button>

              {/* Signature Right Button: Soundwave Voice Mode (when empty) OR Send Arrow (when has text) */}
              {promptText.trim() ? (
                <button
                  type="submit"
                  disabled={isStreaming}
                  aria-label="Send message"
                  className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-[#2563EB] text-white hover:bg-[#3B82F6] transition-colors cursor-pointer"
                >
                  <svg
                    className="h-5 w-5"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="2.5"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                  >
                    <line x1="12" y1="19" x2="12" y2="5" />
                    <polyline points="5 12 12 5 19 12" />
                  </svg>
                </button>
              ) : (
                <button
                  type="button"
                  onClick={handleVoiceWaveButtonClick}
                  aria-label="Voice mode"
                  title="Voice audio mode"
                  className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-[#2563EB] text-white hover:bg-[#3B82F6] transition-colors cursor-pointer"
                >
                  {/* Signature 4-bar sound wave icon */}
                  <svg
                    className="h-5 w-5"
                    viewBox="0 0 24 24"
                    fill="currentColor"
                  >
                    <rect x="5" y="8" width="2.2" height="8" rx="1.1" />
                    <rect x="9.5" y="4" width="2.2" height="16" rx="1.1" />
                    <rect x="14" y="6" width="2.2" height="12" rx="1.1" />
                    <rect x="18.5" y="9" width="2.2" height="6" rx="1.1" />
                  </svg>
                </button>
              )}
            </form>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
