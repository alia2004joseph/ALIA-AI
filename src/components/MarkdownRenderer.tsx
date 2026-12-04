import { useState, type ReactNode } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

interface MarkdownRendererProps {
  content: string;
}

function CodeBlock({ children }: { children: ReactNode }) {
  const [copied, setCopied] = useState(false);

  // Extract raw text from children for copying
  const extractText = (node: ReactNode): string => {
    if (typeof node === 'string') return node;
    if (typeof node === 'number') return String(node);
    if (!node) return '';
    if (Array.isArray(node)) return node.map(extractText).join('');
    if (node && typeof node === 'object' && 'props' in node) {
      const props = (node as { props?: { children?: ReactNode } }).props;
      if (props?.children) {
        return extractText(props.children);
      }
    }
    return '';
  };

  const handleCopy = async () => {
    const text = extractText(children);
    if (!text) return;
    try {
      await navigator.clipboard.writeText(text.trimEnd());
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      // Ignore clipboard write failure
    }
  };

  return (
    <div className="group relative my-3 rounded-[10px] border border-[#242934] bg-[#090B0E]">
      <div className="flex items-center justify-between border-b border-[#1C212B] bg-[#0E1217] px-3.5 py-1.5 text-xs text-[#94A3B8]">
        <span className="font-mono text-[11px] uppercase tracking-wider text-[#64748B]">
          Code
        </span>
        <button
          type="button"
          onClick={handleCopy}
          className="inline-flex items-center gap-1.5 rounded-md px-2 py-0.5 text-xs text-[#94A3B8] transition-colors hover:bg-[#1C212B] hover:text-[#F1F5F9] focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-[#3B82F6] cursor-pointer"
          title="Copy code"
        >
          {copied ? (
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
      <pre className="overflow-x-auto p-4 font-mono text-[13.5px] leading-relaxed text-[#E2E8F0]">
        {children}
      </pre>
    </div>
  );
}

export function MarkdownRenderer({ content }: MarkdownRendererProps) {
  return (
    <div className="alia-markdown text-[15.5px] sm:text-[16px] leading-[1.7] tracking-[0.005em] text-[#F1F5F9] break-words">
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
          p: ({ children }) => (
            <p className="mb-3 last:mb-0 text-[#F1F5F9]">{children}</p>
          ),
          h1: ({ children }) => (
            <h1 className="text-2xl font-bold tracking-tight text-[#F8FAFC] mt-5 mb-3">
              {children}
            </h1>
          ),
          h2: ({ children }) => (
            <h2 className="text-xl font-semibold tracking-tight text-[#F8FAFC] mt-4 mb-2.5">
              {children}
            </h2>
          ),
          h3: ({ children }) => (
            <h3 className="text-lg font-semibold text-[#F8FAFC] mt-3.5 mb-2">
              {children}
            </h3>
          ),
          ul: ({ children }) => (
            <ul className="list-disc pl-6 mb-3 space-y-1.5 text-[#F1F5F9]">
              {children}
            </ul>
          ),
          ol: ({ children }) => (
            <ol className="list-decimal pl-6 mb-3 space-y-1.5 text-[#F1F5F9]">
              {children}
            </ol>
          ),
          li: ({ children }) => <li className="text-[#F1F5F9]">{children}</li>,
          a: ({ href, children }) => (
            <a
              href={href}
              target="_blank"
              rel="noopener noreferrer"
              className="text-[#60A5FA] underline underline-offset-2 hover:text-[#93C5FD] transition-colors"
            >
              {children}
            </a>
          ),
          blockquote: ({ children }) => (
            <blockquote className="border border-[#262B36] bg-[#12151B] rounded-lg px-4 py-2.5 text-[#CBD5E1] my-3">
              {children}
            </blockquote>
          ),
          pre: ({ children }) => <CodeBlock>{children}</CodeBlock>,
          code: ({ className, children, ...props }) => {
            const isBlock = Boolean(className);
            if (isBlock) {
              return (
                <code className={`${className} font-mono text-[#E2E8F0]`} {...props}>
                  {children}
                </code>
              );
            }
            return (
              <code
                className="bg-[#090B0E] border border-[#242934] px-1.5 py-0.5 rounded font-mono text-[0.875em] text-[#E2E8F0]"
                {...props}
              >
                {children}
              </code>
            );
          },
          table: ({ children }) => (
            <div className="overflow-x-auto my-3 rounded-lg border border-[#262B36]">
              <table className="min-w-full border-collapse text-sm tabular-nums">
                {children}
              </table>
            </div>
          ),
          th: ({ children }) => (
            <th className="border-b border-r last:border-r-0 border-[#262B36] bg-[#1B202A] px-3 py-2 text-left font-semibold text-[#F8FAFC]">
              {children}
            </th>
          ),
          td: ({ children }) => (
            <td className="border-b border-r last:border-r-0 border-[#262B36] px-3 py-2 text-[#E2E8F0]">
              {children}
            </td>
          ),
          hr: () => <hr className="border-[#242934] my-4" />,
        }}
      >
        {content}
      </ReactMarkdown>
    </div>
  );
}
