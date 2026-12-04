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

const STARTER_PROMPTS = [
  {
    title: 'Explain complex concepts',
    description: 'Break down how neural networks learn in simple terms',
    prompt: 'Explain how neural networks learn in simple, clear terms with intuitive examples.',
  },
  {
    title: 'Code optimization & review',
    description: 'Analyze code bottlenecks and suggest architectural fixes',
    prompt: 'Review this concept: what are the best practices for structuring a high-throughput Node.js streaming API?',
  },
  {
    title: 'System design & databases',
    description: 'Compare SQL and NoSQL trade-offs for scalable systems',
    prompt: 'What are the architectural trade-offs between PostgreSQL and NoSQL document stores for real-time collaborative apps?',
  },
  {
    title: 'Draft executive summary',
    description: 'Turn raw notes into a crisp project proposal with milestones',
    prompt: 'Help me draft a concise 1-page executive project proposal outlining problem, scope, architecture, and timeline.',
  },
];

export function App() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [promptText, setPromptText] = useState('');
  const [pendingImage, setPendingImage] = useState<ImageAttachment | null>(
    null,
  );
  const [useSearch, setUseSearch] = useState(true);
  const [isStreaming, setIsStreaming] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(() =>
    typeof window !== 'undefined' ? window.innerWidth >= 768 : true,
  );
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

    // Strip code blocks and raw markdown symbols for clean speech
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

  // Copy full message content
  const handleCopyMessage = async (messageId: string, content: string) => {
    try {
      await navigator.clipboard.writeText(content);
      setCopiedMessageId(messageId);
      setTimeout(() => setCopiedMessageId(null), 2000);
    } catch {
      // Ignore clipboard write failure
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

  return (
    <div className="flex min-h-screen w-full bg-[#0F1115] text-[#F1F5F9]">
      {/* Mobile backdrop when sidebar is open */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-40 bg-black/60 backdrop-blur-[1px] md:hidden"
          onClick={() => setSidebarOpen(false)}
          aria-hidden="true"
        />
      )}

      {/* SIDEBAR */}
      <aside
        className={`fixed inset-y-0 left-0 z-50 flex w-[260px] shrink-0 flex-col border-r border-[#242934] bg-[#0B0D11] p-5 transition-transform duration-200 ease-[cubic-bezier(0.16,1,0.3,1)] md:sticky md:top-0 md:h-screen ${
          sidebarOpen
            ? 'translate-x-0'
            : '-translate-x-full md:-ml-[260px]'
        }`}
        aria-label="ALIA AI Sidebar"
      >
        <div className="flex items-start justify-between gap-2">
          <div>
            <div className="flex items-center gap-2.5 mb-1">
              <span className="flex h-7 w-7 items-center justify-center rounded-lg border border-[#2563EB]/35 bg-[#2563EB]/15 text-xs font-bold text-[#60A5FA]">
                A
              </span>
              <span className="text-[20px] font-bold tracking-tight text-[#F8FAFC] whitespace-nowrap">
                ALIA AI
              </span>
            </div>
            <div className="text-[13px] text-[#94A3B8] mb-6">
              Intelligent Assistant
            </div>
          </div>
          <button
            type="button"
            onClick={() => setSidebarOpen(false)}
            className="flex h-10 w-10 items-center justify-center rounded-lg text-[#94A3B8] transition-colors duration-150 hover:bg-[#161920] hover:text-[#F8FAFC] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3B82F6] cursor-pointer"
            aria-label="Close sidebar"
            title="Collapse sidebar"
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
          className="flex w-full min-h-[42px] items-center justify-center gap-2 rounded-[10px] border border-[#2A303C] bg-[#161920] px-4 py-2 text-[14px] font-medium text-[#F1F5F9] transition-colors duration-150 hover:border-[#3A4252] hover:bg-[#1E232E] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3B82F6] disabled:opacity-50 whitespace-nowrap cursor-pointer"
        >
          <svg
            className="h-4 w-4 text-[#60A5FA]"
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

        <hr className="my-5 border-[#242934]" />

        <div className="mt-auto space-y-1.5 text-[12px] leading-relaxed text-[#94A3B8]">
          <p className="font-medium text-[#CBD5E1]">ALIA AI</p>
          <p>AI can make mistakes. Verify important information.</p>
        </div>
      </aside>

      {/* MAIN CONTENT */}
      <div className="flex min-h-screen flex-1 flex-col min-w-0">
        {/* Top bar with sidebar toggle when collapsed */}
        <header className="sticky top-0 z-30 flex h-12 items-center px-3 sm:px-5 bg-transparent">
          {!sidebarOpen && (
            <button
              type="button"
              onClick={() => setSidebarOpen(true)}
              className="flex h-10 w-10 items-center justify-center rounded-lg border border-[#262B36] bg-[#161920]/90 text-[#CBD5E1] transition-colors duration-150 hover:border-[#3A4252] hover:bg-[#1E232E] hover:text-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3B82F6] cursor-pointer"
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
                <path d="M9 18l6-6-6-6" />
              </svg>
            </button>
          )}
        </header>

        {/* Centered container (max-width: 950px) */}
        <main className="mx-auto flex w-full max-w-[950px] flex-1 flex-col px-3 sm:px-6 pt-2 pb-4">
          {/* WELCOME SCREEN */}
          {messages.length === 0 && (
            <div className="flex flex-1 flex-col items-center justify-start pt-6 sm:pt-14">
              <div className="mb-4 flex h-12 w-12 items-center justify-center rounded-xl border border-[#2563EB]/35 bg-[#2563EB]/15 text-lg font-bold text-[#60A5FA]">
                A
              </div>
              <h1 className="text-center text-[28px] sm:text-[40px] font-bold tracking-tight text-[#F8FAFC] text-balance">
                ALIA AI
              </h1>
              <p className="text-center text-[15px] sm:text-[18px] text-[#94A3B8] mt-2 mb-8 px-2">
                How can I help you today?
              </p>

              {/* SUGGESTED STARTER PROMPT CARDS */}
              <div className="w-full max-w-[800px] grid grid-cols-1 sm:grid-cols-2 gap-3 mb-8">
                {STARTER_PROMPTS.map((item) => (
                  <button
                    key={item.title}
                    type="button"
                    onClick={() => handleSendPrompt(item.prompt)}
                    className="flex flex-col text-left p-4 rounded-xl border border-[#242934] bg-[#161920] hover:border-[#3B82F6] hover:bg-[#1B202A] transition-all duration-150 group cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3B82F6]"
                  >
                    <span className="text-sm font-semibold text-[#F1F5F9] group-hover:text-[#60A5FA] transition-colors">
                      {item.title}
                    </span>
                    <span className="text-xs text-[#94A3B8] mt-1 line-clamp-2">
                      {item.description}
                    </span>
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* CHAT HISTORY */}
          {messages.length > 0 && (
            <div className="flex-1 space-y-4 pb-6">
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
                    className={`flex items-start gap-3.5 rounded-xl border px-4 py-3.5 sm:px-5 sm:py-4 ${
                      isUser
                        ? 'border-[#2B3240] bg-[#1C212B]'
                        : 'border-[#242934] bg-[#161920]'
                    }`}
                  >
                    {isUser ? (
                      <div
                        className="mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-lg border border-[#343C4D] bg-[#252B37] text-[#E2E8F0]"
                        aria-label="User"
                      >
                        <svg
                          className="h-4 w-4"
                          viewBox="0 0 24 24"
                          fill="currentColor"
                        >
                          <path d="M12 12c2.21 0 4-1.79 4-4s-1.79-4-4-4-4 1.79-4 4 1.79 4 4 4zm0 2c-2.67 0-8 1.34-8 4v2h16v-2c0-2.66-5.33-4-8-4z" />
                        </svg>
                      </div>
                    ) : (
                      <div
                        className="mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-lg border border-[#2563EB]/35 bg-[#2563EB]/15 text-sm font-bold text-[#60A5FA]"
                        aria-label="ALIA AI"
                      >
                        A
                      </div>
                    )}

                    <div className="min-w-0 flex-1 space-y-3 pt-0.5">
                      {message.image && (
                        <img
                          src={message.image.previewUrl}
                          alt={message.image.name || 'Uploaded image'}
                          referrerPolicy="no-referrer"
                          className="max-w-full sm:max-w-[400px] h-auto rounded-lg border border-[#2B3240] object-contain"
                        />
                      )}

                      {displayContent ? (
                        <MarkdownRenderer content={displayContent} />
                      ) : (
                        isLastAssistant && (
                          <p className="text-[16px] leading-[1.7] text-[#60A5FA]">
                            ▌
                          </p>
                        )
                      )}

                      {/* Assistant action bar (Voice read aloud & Copy response) */}
                      {!isUser && message.content && (
                        <div className="flex items-center gap-2 pt-1 border-t border-[#1F2430]">
                          {/* Read aloud button */}
                          <button
                            type="button"
                            onClick={() => toggleSpeakMessage(message.id, message.content)}
                            className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs transition-colors cursor-pointer ${
                              isSpeakingThis
                                ? 'bg-[#2563EB]/20 text-[#60A5FA] border border-[#2563EB]/40'
                                : 'text-[#94A3B8] hover:text-[#F1F5F9] hover:bg-[#1E232E]'
                            }`}
                            title={isSpeakingThis ? 'Stop speaking' : 'Read aloud'}
                          >
                            {isSpeakingThis ? (
                              <>
                                <svg
                                  className="h-3.5 w-3.5 animate-pulse text-[#60A5FA]"
                                  viewBox="0 0 24 24"
                                  fill="currentColor"
                                >
                                  <rect x="6" y="4" width="4" height="16" rx="1" />
                                  <rect x="14" y="4" width="4" height="16" rx="1" />
                                </svg>
                                <span>Stop</span>
                              </>
                            ) : (
                              <>
                                <svg
                                  className="h-3.5 w-3.5"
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
                                <span>Read aloud</span>
                              </>
                            )}
                          </button>

                          {/* Copy response button */}
                          <button
                            type="button"
                            onClick={() => handleCopyMessage(message.id, message.content)}
                            className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs text-[#94A3B8] hover:text-[#F1F5F9] hover:bg-[#1E232E] transition-colors cursor-pointer"
                            title="Copy full response"
                          >
                            {isCopiedThis ? (
                              <>
                                <svg
                                  className="h-3.5 w-3.5 text-emerald-400"
                                  viewBox="0 0 24 24"
                                  fill="none"
                                  stroke="currentColor"
                                  strokeWidth="2.5"
                                  strokeLinecap="round"
                                  strokeLinejoin="round"
                                >
                                  <path d="M20 6L9 17l-5-5" />
                                </svg>
                                <span className="text-emerald-400">Copied!</span>
                              </>
                            ) : (
                              <>
                                <svg
                                  className="h-3.5 w-3.5"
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
                                <span>Copy</span>
                              </>
                            )}
                          </button>
                        </div>
                      )}

                      {message.sources && message.sources.length > 0 && (
                        <div className="border-t border-[#242934] pt-2.5">
                          <details className="text-xs text-[#94A3B8]">
                            <summary className="cursor-pointer font-medium hover:text-[#CBD5E1] transition-colors">
                              Sources ({message.sources.length})
                            </summary>
                            <ul className="mt-2 space-y-1 pl-4 list-disc">
                              {message.sources.map((src) => (
                                <li key={src.uri}>
                                  <a
                                    href={src.uri}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="text-[#60A5FA] hover:text-[#93C5FD] hover:underline break-all"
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
                        <details className="rounded-lg border border-[#242934] bg-[#090B0E] px-3 py-2 text-xs text-[#94A3B8]">
                          <summary className="cursor-pointer font-medium text-[#CBD5E1]">
                            Technical details (for troubleshooting)
                          </summary>
                          <pre className="mt-2 overflow-x-auto font-mono text-xs text-[#E2E8F0]">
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

          {/* CUSTOM STICKY BOTTOM COMPOSER */}
          <div className="sticky bottom-0 z-20 mt-auto w-full bg-[#0F1115]/95 pt-2.5 pb-4 backdrop-blur-sm">
            {pendingImage && (
              <div className="mb-2 flex items-center justify-between gap-3 rounded-xl border border-[#2B3240] bg-[#181C24] px-3 py-2">
                <div className="flex min-w-0 items-center gap-2.5">
                  <img
                    src={pendingImage.previewUrl}
                    alt={pendingImage.name || 'Attached image'}
                    referrerPolicy="no-referrer"
                    className="h-8 w-8 shrink-0 rounded-md border border-[#2B3240] object-cover"
                  />
                  <span className="truncate text-[13px] text-[#CBD5E1]">
                    Image attached — will be sent with your next message
                  </span>
                </div>
                <button
                  type="button"
                  onClick={() => setPendingImage(null)}
                  className="shrink-0 rounded-lg border border-[#2E3543] bg-[#1F2430] px-3 py-1 text-xs font-medium text-[#E2E8F0] transition-colors hover:bg-[#272D3B] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3B82F6] whitespace-nowrap cursor-pointer"
                >
                  Remove
                </button>
              </div>
            )}

            <form
              onSubmit={handleSubmit}
              className="flex w-full flex-nowrap items-center gap-2 rounded-2xl border border-[#2B3240] bg-[#181C24] p-1.5 sm:p-2 transition-colors focus-within:border-[#3B82F6]"
            >
              {/* "+" attach popover menu */}
              <div className="relative shrink-0" ref={attachMenuRef}>
                <button
                  type="button"
                  onClick={() => setAttachMenuOpen((prev) => !prev)}
                  className="flex h-10 w-10 sm:h-[42px] sm:w-[42px] items-center justify-center rounded-xl border border-[#2B3240] bg-[#1F2430] text-[#E2E8F0] transition-colors duration-150 hover:border-[#3A4252] hover:bg-[#272D3B] hover:text-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3B82F6] cursor-pointer"
                  aria-label="Attachments and tools"
                  aria-expanded={attachMenuOpen}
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
                  <div className="absolute bottom-full left-0 z-50 mb-3 w-72 rounded-xl border border-[#2B3240] bg-[#181C24] p-4 shadow-2xl">
                    <div className="flex items-center gap-2 text-[14px] font-semibold text-[#F8FAFC]">
                      <svg
                        className="h-4 w-4 text-[#60A5FA]"
                        viewBox="0 0 24 24"
                        fill="none"
                        stroke="currentColor"
                        strokeWidth="2"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                      >
                        <path d="M21.44 11.05l-9.19 9.19a6 6 0 0 1-8.49-8.49l9.19-9.19a4 4 0 0 1 5.66 5.66l-9.2 9.19a2 2 0 0 1-2.83-2.83l8.49-8.48" />
                      </svg>
                      <span>Add photos &amp; files</span>
                    </div>
                    <div className="mt-0.5 mb-2.5 text-[12px] text-[#94A3B8]">
                      Upload PNG, JPG, or JPEG from computer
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
                      className="w-full rounded-lg border border-dashed border-[#343C4D] bg-[#12151B] px-3 py-2 text-left text-[13px] text-[#CBD5E1] transition-colors hover:border-[#3B82F6] hover:bg-[#1B202A] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3B82F6] cursor-pointer"
                    >
                      Browse image file...
                    </button>

                    <hr className="my-3.5 border-[#242934]" />

                    <div className="flex items-center justify-between gap-3">
                      <div>
                        <div className="flex items-center gap-2 text-[14px] font-semibold text-[#F8FAFC]">
                          <svg
                            className="h-4 w-4 text-[#60A5FA]"
                            viewBox="0 0 24 24"
                            fill="none"
                            stroke="currentColor"
                            strokeWidth="2"
                            strokeLinecap="round"
                            strokeLinejoin="round"
                          >
                            <circle cx="12" cy="12" r="10" />
                            <path d="M2 12h20M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z" />
                          </svg>
                          <span>Web search</span>
                        </div>
                        <div className="mt-0.5 text-[12px] text-[#94A3B8]">
                          Let ALIA AI look up current info
                        </div>
                      </div>
                      <button
                        type="button"
                        role="switch"
                        aria-checked={useSearch}
                        aria-label="Enable web search"
                        onClick={() => setUseSearch((prev) => !prev)}
                        className={`relative inline-flex h-6 w-11 shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#3B82F6] ${
                          useSearch ? 'bg-[#2563EB]' : 'bg-[#2E3543]'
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

              {/* Text input */}
              <input
                ref={textInputRef}
                type="text"
                value={promptText}
                onChange={(e) => setPromptText(e.target.value)}
                placeholder={isListening ? 'Listening... speak now' : 'Message ALIA AI...'}
                aria-label="Message ALIA AI"
                disabled={isStreaming}
                className={`min-w-0 flex-1 bg-transparent px-2 py-2 text-[14px] sm:text-[15px] text-[#F1F5F9] focus:outline-none disabled:opacity-70 ${
                  isListening ? 'placeholder-[#60A5FA]' : 'placeholder-[#64748B]'
                }`}
              />

              {/* Voice dictation microphone button */}
              <button
                type="button"
                onClick={toggleListening}
                disabled={isStreaming}
                title={isListening ? 'Stop listening' : 'Dictate with voice'}
                className={`flex h-10 w-10 sm:h-[42px] sm:w-[42px] shrink-0 items-center justify-center rounded-xl border transition-all duration-150 cursor-pointer disabled:opacity-50 ${
                  isListening
                    ? 'border-[#2563EB] bg-[#2563EB]/25 text-[#60A5FA] animate-pulse ring-2 ring-[#2563EB]/40'
                    : 'border-[#2B3240] bg-[#1F2430] text-[#94A3B8] hover:border-[#3A4252] hover:bg-[#272D3B] hover:text-[#F8FAFC]'
                }`}
              >
                <svg
                  className="h-4 w-4 sm:h-5 sm:w-5"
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

              {/* Cobalt Send button */}
              <button
                type="submit"
                disabled={isStreaming || !promptText.trim()}
                aria-label="Send message"
                className="flex h-10 w-10 sm:h-[42px] sm:w-[42px] shrink-0 items-center justify-center rounded-xl bg-[#2563EB] text-white transition-colors duration-150 hover:bg-[#3B82F6] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#60A5FA] disabled:bg-[#1F2430] disabled:text-[#64748B] cursor-pointer disabled:cursor-not-allowed"
              >
                <svg
                  className="h-4 w-4 sm:h-5 sm:w-5"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2.2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                >
                  <path d="M22 2L11 13" />
                  <path d="M22 2l-7 20-4-9-9-4 20-7z" />
                </svg>
              </button>
            </form>
          </div>
        </main>
      </div>
    </div>
  );
}

export default App;
