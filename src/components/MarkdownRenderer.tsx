import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

interface MarkdownRendererProps {
  content: string;
}

export function MarkdownRenderer({ content }: MarkdownRendererProps) {
  return (
    <div className="alia-markdown text-[16px] leading-[1.7] text-[#f5f5f5] break-words">
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
          p: ({ children }) => (
            <p className="mb-3 last:mb-0 text-[#f5f5f5]">{children}</p>
          ),
          h1: ({ children }) => (
            <h1 className="text-2xl font-bold text-[#f5f5f5] mt-5 mb-3">
              {children}
            </h1>
          ),
          h2: ({ children }) => (
            <h2 className="text-xl font-bold text-[#f5f5f5] mt-4 mb-2.5">
              {children}
            </h2>
          ),
          h3: ({ children }) => (
            <h3 className="text-lg font-semibold text-[#f5f5f5] mt-3.5 mb-2">
              {children}
            </h3>
          ),
          ul: ({ children }) => (
            <ul className="list-disc pl-6 mb-3 space-y-1 text-[#f5f5f5]">
              {children}
            </ul>
          ),
          ol: ({ children }) => (
            <ol className="list-decimal pl-6 mb-3 space-y-1 text-[#f5f5f5]">
              {children}
            </ol>
          ),
          li: ({ children }) => <li className="text-[#f5f5f5]">{children}</li>,
          a: ({ href, children }) => (
            <a
              href={href}
              target="_blank"
              rel="noopener noreferrer"
              className="text-sky-400 underline hover:text-sky-300"
            >
              {children}
            </a>
          ),
          blockquote: ({ children }) => (
            <blockquote className="border-l-4 border-[#4a4a4a] pl-4 italic text-[#d6d6d6] my-3">
              {children}
            </blockquote>
          ),
          pre: ({ children }) => (
            <pre className="bg-[#111111] rounded-[10px] p-[15px] my-3 overflow-x-auto text-sm leading-relaxed text-[#f5f5f5]">
              {children}
            </pre>
          ),
          code: ({ className, children, ...props }) => {
            const isBlock = Boolean(className);
            if (isBlock) {
              return (
                <code className={`${className} text-[#f5f5f5]`} {...props}>
                  {children}
                </code>
              );
            }
            return (
              <code
                className="bg-[#111111] px-1.5 py-0.5 rounded text-[0.9em] text-[#f5f5f5]"
                {...props}
              >
                {children}
              </code>
            );
          },
          table: ({ children }) => (
            <div className="overflow-x-auto my-3">
              <table className="min-w-full border-collapse border border-[#444444] text-sm">
                {children}
              </table>
            </div>
          ),
          th: ({ children }) => (
            <th className="border border-[#444444] bg-[#2a2a2a] px-3 py-2 text-left font-semibold text-[#f5f5f5]">
              {children}
            </th>
          ),
          td: ({ children }) => (
            <td className="border border-[#444444] px-3 py-2 text-[#f5f5f5]">
              {children}
            </td>
          ),
          hr: () => <hr className="border-[#3a3a3a] my-4" />,
        }}
      >
        {content}
      </ReactMarkdown>
    </div>
  );
}
