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

export function App() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [promptText, setPromptText] = useState('');
  const [pendingImage, setPendingImage] = useState<ImageAttachment | null>(
    null,
  );
  const [useSearch, setUseSearch] = useState(true);
  const [isStreaming, setIsStreaming] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [attachMenuOpen, setAttachMenuOpen] = useState(false);

  const attachMenuRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const textInputRef = useRef<HTMLInputElement>(null);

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

  const handleNewChat = () => {
    if (isStreaming) return;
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

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    const prompt = promptText.trim();
    if (!prompt || isStreaming) return;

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
                content: fullResponse || "ALIA AI couldn't complete that request right now.\n\nPlease try again.",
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

  return (
    <div className="flex min-h-screen w-full bg-[#212121] text-[#f5f5f5]">
      {/* Mobile backdrop when sidebar is open */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-40 bg-black/50 md:hidden"
          onClick={() => setSidebarOpen(false)}
          aria-hidden="true"
        />
      )}

      {/* SIDEBAR */}
      <aside
        className={`fixed inset-y-0 left-0 z-50 flex w-[260px] shrink-0 flex-col bg-[#171717] p-5 transition-transform duration-200 md:sticky md:top-0 md:h-screen ${
          sidebarOpen
            ? 'translate-x-0'
            : '-translate-x-full md:-ml-[260px]'
        }`}
        aria-label="ALIA AI Sidebar"
      >
        <div className="flex items-start justify-between">
          <div>
            <div className="text-[24px] font-bold leading-tight text-[#f5f5f5] mb-[4px]">
              ALIA AI
            </div>
            <div className="text-[13px] text-[#9b9b9b] mb-[25px]">
              Intelligent Assistant
            </div>
          </div>
          <button
            type="button"
            onClick={() => setSidebarOpen(false)}
            className="rounded-lg p-1.5 text-[#9b9b9b] hover:bg-[#2f2f2f] hover:text-white cursor-pointer"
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
          className="w-full min-h-[42px] rounded-[10px] border border-[#444444] bg-[#2f2f2f] px-4 py-2 text-[15px] font-medium text-white transition-colors hover:border-[#666666] hover:bg-[#3a3a3a] disabled:opacity-60 cursor-pointer"
        >
          ＋ New Chat
        </button>

        <hr className="my-5 border-[#333333]" />

        <div className="space-y-2 text-[12px] text-[#9b9b9b]">
          <p>ALIA AI</p>
          <p>AI can make mistakes. Verify important information.</p>
        </div>
      </aside>

      {/* MAIN CONTENT */}
      <div className="flex min-h-screen flex-1 flex-col min-w-0">
        {/* Transparent header with sidebar expand button */}
        <header className="sticky top-0 z-30 flex h-[2.75rem] items-center px-3 bg-transparent">
          {!sidebarOpen && (
            <button
              type="button"
              onClick={() => setSidebarOpen(true)}
              className="rounded-lg bg-[#212121]/80 p-2 text-[#d6d6d6] hover:bg-[#2f2f2f] hover:text-white cursor-pointer"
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
        <main className="mx-auto flex w-full max-w-[950px] flex-1 flex-col px-2.5 sm:px-6 pt-2 pb-4">
          {/* WELCOME SCREEN */}
          {messages.length === 0 && (
            <div className="flex flex-1 flex-col items-center justify-start">
              <h1 className="text-center text-[26px] sm:text-[40px] font-bold text-white mt-5 sm:mt-[90px]">
                ALIA AI
              </h1>
              <p className="text-center text-[14px] sm:text-[18px] text-[#b4b4b4] mt-[10px] mb-5 sm:mb-[40px] px-2">
                How can I help you today?
              </p>
            </div>
          )}

          {/* CHAT HISTORY */}
          {messages.length > 0 && (
            <div className="flex-1 space-y-6 pb-6">
              {messages.map((message, index) => {
                const isLastAssistant =
                  isStreaming &&
                  index === messages.length - 1 &&
                  message.role === 'assistant';
                const displayContent = isLastAssistant
                  ? `${message.content}▌`
                  : message.content;

                return (
                  <div
                    key={message.id}
                    className="flex items-start gap-3 sm:gap-4"
                  >
                    {/* Avatar matching Streamlit st.chat_message */}
                    {message.role === 'user' ? (
                      <div
                        className="mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-[#ff4b4b]/90 text-white"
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
                        className="mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-[#ffa421]/90 text-[#171717] font-bold text-sm"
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
                          className="max-w-full sm:max-w-[400px] h-auto rounded-lg object-contain"
                        />
                      )}

                      {displayContent ? (
                        <MarkdownRenderer content={displayContent} />
                      ) : (
                        isLastAssistant && (
                          <p className="text-[16px] leading-[1.7] text-[#f5f5f5]">
                            ▌
                          </p>
                        )
                      )}

                      {message.sources && message.sources.length > 0 && (
                        <div className="pt-1">
                          <details className="text-xs text-[#9b9b9b]">
                            <summary className="cursor-pointer hover:text-[#d6d6d6]">
                              Sources ({message.sources.length})
                            </summary>
                            <ul className="mt-2 space-y-1 pl-4 list-disc">
                              {message.sources.map((src) => (
                                <li key={src.uri}>
                                  <a
                                    href={src.uri}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="text-sky-400 hover:underline break-all"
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
                        <details className="rounded-lg border border-[#3a3a3a] bg-[#1a1a1a] px-3 py-2 text-xs text-[#d6d6d6]">
                          <summary className="cursor-pointer font-medium">
                            Technical details (for troubleshooting)
                          </summary>
                          <pre className="mt-2 overflow-x-auto rounded bg-[#111111] p-2.5 text-xs text-[#f5f5f5]">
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

          {/* CUSTOM STICKY BOTTOM BAR */}
          <div className="sticky bottom-0 z-20 mt-auto bg-[#212121] pt-[10px] pb-[18px] w-full">
            {pendingImage && (
              <div className="mb-2 flex items-center justify-between gap-2">
                <div className="inline-block rounded-[10px] border border-[#4a4a4a] bg-[#2f2f2f] px-[10px] py-[4px] text-[13px] text-[#d6d6d6]">
                  🖼️ Image attached — will be sent with your next message
                </div>
                <button
                  type="button"
                  onClick={() => setPendingImage(null)}
                  className="shrink-0 rounded-lg border border-[#4a4a4a] bg-[#2f2f2f] px-3 py-1 text-xs text-[#f5f5f5] hover:bg-[#3a3a3a] cursor-pointer"
                >
                  Remove
                </button>
              </div>
            )}

            <form
              onSubmit={handleSubmit}
              className="flex w-full flex-nowrap items-center gap-1.5 sm:gap-2.5"
            >
              {/* "+" attach popover menu */}
              <div className="relative shrink-0" ref={attachMenuRef}>
                <button
                  type="button"
                  onClick={() => setAttachMenuOpen((prev) => !prev)}
                  className="rounded-[22px] border border-[#4a4a4a] bg-[#2f2f2f] px-[8px] sm:px-[14px] py-[6px] sm:py-[8px] text-[15px] sm:text-[18px] text-white transition-colors hover:bg-[#3a3a3a] cursor-pointer"
                  aria-label="Attachments and tools"
                  aria-expanded={attachMenuOpen}
                >
                  ➕
                </button>

                {attachMenuOpen && (
                  <div className="absolute bottom-full left-0 mb-2 w-72 rounded-xl border border-[#444444] bg-[#262626] p-4 shadow-2xl z-50">
                    <div className="text-[15px] font-medium text-[#f5f5f5]">
                      📎 Add photos &amp; files
                    </div>
                    <div className="text-[12px] text-[#9b9b9b] mb-2.5">
                      Upload from computer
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
                      className="w-full rounded-lg border border-dashed border-[#555555] bg-[#1e1e1e] px-3 py-2 text-left text-[13px] text-[#d6d6d6] hover:border-[#777777] hover:bg-[#2c2c2c] cursor-pointer"
                    >
                      Browse PNG, JPG, JPEG...
                    </button>

                    <hr className="my-3.5 border-[#3a3a3a]" />

                    <div className="flex items-center justify-between gap-3">
                      <div>
                        <div className="text-[15px] font-medium text-[#f5f5f5]">
                          🌐 Web search
                        </div>
                        <div className="text-[12px] text-[#9b9b9b]">
                          Let ALIA AI look up current info
                        </div>
                      </div>
                      <button
                        type="button"
                        role="switch"
                        aria-checked={useSearch}
                        aria-label="Enable web search"
                        onClick={() => setUseSearch((prev) => !prev)}
                        className={`relative inline-flex h-6 w-11 shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ${
                          useSearch ? 'bg-[#ff4b4b]' : 'bg-[#4a4a4a]'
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
                placeholder="Message ALIA AI..."
                aria-label="Message ALIA AI"
                disabled={isStreaming}
                className="min-w-0 flex-1 rounded-[22px] border border-[#4a4a4a] bg-[#2f2f2f] px-3 sm:px-4 py-2 sm:py-[10px] text-[13px] sm:text-[15px] text-white placeholder-[#9b9b9b] focus:border-[#666666] focus:outline-none disabled:opacity-70"
              />

              {/* Circular white Send button */}
              <button
                type="submit"
                disabled={isStreaming || !promptText.trim()}
                aria-label="Send message"
                className="flex h-[36px] w-[36px] min-w-[36px] sm:h-[42px] sm:w-[42px] sm:min-w-[42px] shrink-0 items-center justify-center rounded-full bg-white text-[15px] sm:text-[18px] text-[#1f1f1f] transition-colors hover:bg-[#e6e6e6] disabled:opacity-50 cursor-pointer disabled:cursor-not-allowed"
              >
                ➤
              </button>
            </form>
          </div>
        </main>
      </div>
    </div>
  );
}

export default App;
