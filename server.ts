import 'dotenv/config';
import { GoogleGenAI, type Content, type Part } from '@google/genai';
import express, { type Request, type Response } from 'express';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const PORT = Number(process.env.PORT) || 3000;
const HOST = '0.0.0.0';
const MODEL_NAME = 'gemini-4-hydrogen';

const SYSTEM_INSTRUCTION = `
You are Alia, a helpful and professional AI assistant.
If asked your name, reply exactly: "I am Alia." Never claim or invent a different name.

You help users with:
- programming
- engineering
- learning
- research
- writing
- explanations
- problem solving
- general questions

When the user appears to be a beginner,
explain concepts clearly and step by step.

When writing code:
- use readable code
- use proper formatting
- avoid unnecessary complexity
- explain important parts when useful

If a question requires current information,
use the available web search tool when possible.

Never pretend information is current if you have not verified it.

Be professional, clear and conversational.
`.trim();

const ASSISTANT_NAME_RESPONSE = 'I am Alia.';

const ANNAMARY_RESPONSE =
  '**Ashaba Annamary** is a special girl whom God has sent to Alia. She brings warmth, grace, and quiet light into every moment—a rare, gentle soul whose kindness, beauty, and presence feel like a true blessing. Some people cross our path by chance, but Ashaba Annamary is a gift sent with purpose, filling Alia’s world with joy, peace, and unforgettable love.';

function isAssistantNameQuestion(prompt: string): boolean {
  const normalizedPrompt = prompt
    .toLowerCase()
    .replace(/[’]/g, "'")
    .replace(/\s+/g, ' ')
    .trim();

  return /\b(?:what(?:'s| is) your name|what (?:should|can|do) i call you|may i know your name|tell me your name|who are you|who am i speaking to)\b/.test(
    normalizedPrompt,
  );
}

function isAnnamaryQuestion(prompt: string): boolean {
  const normalizedPrompt = prompt
    .toLowerCase()
    .replace(/[^\w\s]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();

  return /\b(?:annamary|anna mary|ashaba annamary)\b/.test(normalizedPrompt);
}

function getApiKeys(): string[] {
  const candidates = [
    process.env.GEMINI_API_KEY,
    process.env.GEMINI_KEY_1,
    process.env.GEMINI_KEY_2,
    process.env.GEMINI_KEY_3,
    process.env.GEMINI_KEY_4,
    process.env.GEMINI_KEY_5,
  ];
  return candidates.filter((key): key is string => Boolean(key && key.trim()));
}

let currentKeyIndex = 0;

function createGeminiClient(apiKey: string): GoogleGenAI {
  return new GoogleGenAI({
    apiKey,
    httpOptions: {
      headers: {
        'User-Agent': 'aistudio-build',
      },
    },
  });
}

function isRateLimitError(error: unknown): boolean {
  const text = (error instanceof Error ? error.message : String(error)).toLowerCase();
  return (
    text.includes('429') ||
    text.includes('resource_exhausted') ||
    text.includes('quota') ||
    text.includes('rate limit')
  );
}

interface ChatMessageInput {
  role: 'user' | 'assistant';
  content: string;
  image?: {
    data: string;
    mimeType: string;
  };
}

interface ChatRequestBody {
  messages?: ChatMessageInput[];
  useSearch?: boolean;
}

interface GroundingSource {
  title: string;
  uri: string;
}

const app = express();
app.use(express.json({ limit: '20mb' }));

app.get('/api/health', (_req: Request, res: Response) => {
  res.json({ ok: true });
});

app.post('/api/chat', async (req: Request, res: Response) => {
  const body = req.body as ChatRequestBody | undefined;
  const messages = body?.messages;
  const useSearch = body?.useSearch ?? true;

  if (!Array.isArray(messages) || messages.length === 0) {
    res.status(400).json({ error: 'Messages array is required.' });
    return;
  }

  const lastUserMessage = [...messages]
    .reverse()
    .find((message) => message?.role === 'user' && typeof message.content === 'string');

  if (lastUserMessage && isAssistantNameQuestion(lastUserMessage.content)) {
    res.setHeader('Content-Type', 'text/event-stream; charset=utf-8');
    res.setHeader('Cache-Control', 'no-cache, no-transform');
    res.setHeader('Connection', 'keep-alive');
    res.flushHeaders();
    res.write(`data: ${JSON.stringify({ text: ASSISTANT_NAME_RESPONSE })}\n\n`);
    res.write(`data: ${JSON.stringify({ done: true })}\n\n`);
    res.end();
    return;
  }

  if (lastUserMessage && isAnnamaryQuestion(lastUserMessage.content)) {
    res.setHeader('Content-Type', 'text/event-stream; charset=utf-8');
    res.setHeader('Cache-Control', 'no-cache, no-transform');
    res.setHeader('Connection', 'keep-alive');
    res.flushHeaders();
    res.write(`data: ${JSON.stringify({ text: ANNAMARY_RESPONSE })}\n\n`);
    res.write(`data: ${JSON.stringify({ done: true })}\n\n`);
    res.end();
    return;
  }

  const apiKeys = getApiKeys();
  if (apiKeys.length === 0) {
    res.status(500).json({
      error: 'GEMINI_API_KEY is not configured on the server.',
      code: 'MISSING_API_KEY',
    });
    return;
  }

  const contents: Content[] = messages
    .filter(
      (msg): msg is ChatMessageInput =>
        Boolean(msg) &&
        (msg.role === 'user' || msg.role === 'assistant') &&
        typeof msg.content === 'string' &&
        msg.content.trim().length > 0,
    )
    .map((msg) => {
      const parts: Part[] = [];
      if (msg.image?.data && msg.image?.mimeType) {
        parts.push({
          inlineData: {
            mimeType: msg.image.mimeType,
            data: msg.image.data,
          },
        });
      }
      parts.push({ text: msg.content });
      return {
        role: msg.role === 'assistant' ? 'model' : 'user',
        parts,
      };
    });

  if (contents.length === 0) {
    res.status(400).json({ error: 'At least one valid message is required.' });
    return;
  }

  const tools = useSearch ? [{ googleSearch: {} }] : undefined;

  res.setHeader('Content-Type', 'text/event-stream; charset=utf-8');
  res.setHeader('Cache-Control', 'no-cache, no-transform');
  res.setHeader('Connection', 'keep-alive');
  res.flushHeaders();

  const sendEvent = (payload: Record<string, unknown>) => {
    res.write(`data: ${JSON.stringify(payload)}\n\n`);
  };

  let lastError: unknown = null;
  const totalKeys = apiKeys.length;
  const startIndex = currentKeyIndex % totalKeys;

  for (let attempt = 0; attempt < totalKeys; attempt++) {
    const keyIndex = (startIndex + attempt) % totalKeys;
    const apiKey = apiKeys[keyIndex];

    try {
      const ai = createGeminiClient(apiKey);
      const responseStream = await ai.models.generateContentStream({
        model: MODEL_NAME,
        contents,
        config: {
          systemInstruction: SYSTEM_INSTRUCTION,
          ...(tools ? { tools } : {}),
        },
      });

      currentKeyIndex = keyIndex;
      const seenUris = new Set<string>();
      const collectedSources: GroundingSource[] = [];

      for await (const chunk of responseStream) {
        if (chunk.text) {
          sendEvent({ text: chunk.text });
        }

        const groundingChunks =
          chunk.candidates?.[0]?.groundingMetadata?.groundingChunks;
        if (Array.isArray(groundingChunks)) {
          for (const gChunk of groundingChunks) {
            const web = gChunk.web;
            if (web?.uri && !seenUris.has(web.uri)) {
              seenUris.add(web.uri);
              collectedSources.push({
                uri: web.uri,
                title: web.title || web.uri,
              });
            }
          }
        }
      }

      if (collectedSources.length > 0) {
        sendEvent({ sources: collectedSources });
      }
      sendEvent({ done: true });
      res.end();
      return;
    } catch (error) {
      lastError = error;
      if (isRateLimitError(error) && attempt < totalKeys - 1) {
        continue;
      }
      break;
    }
  }

  const errorName = lastError instanceof Error ? lastError.name : 'Error';
  const errorMessage =
    lastError instanceof Error ? lastError.message : String(lastError);
  const errorLower = errorMessage.toLowerCase();

  let code = 'REQUEST_FAILED';
  if (isRateLimitError(lastError)) {
    code = apiKeys.length > 1 ? 'ALL_GEMINI_KEYS_EXHAUSTED' : 'RATE_LIMITED';
  } else if (
    errorLower.includes('network') ||
    errorLower.includes('fetch') ||
    errorLower.includes('econn') ||
    errorLower.includes('enotfound')
  ) {
    code = 'NETWORK_ERROR';
  }

  sendEvent({
    error: errorMessage,
    code,
    detail: `${errorName}: ${errorMessage}`,
  });
  res.end();
});

async function startServer() {
  const isProd = process.env.NODE_ENV === 'production';

  if (!isProd) {
    const { createServer: createViteServer } = await import('vite');
    const vite = await createViteServer({
      server: { middlewareMode: true, hmr: false },
      appType: 'spa',
    });
    app.use(vite.middlewares);
  } else {
    const distDir = path.resolve(__dirname, 'dist');
    app.use(express.static(distDir));
    app.get('/{*path}', (_req: Request, res: Response) => {
      const indexPath = path.join(distDir, 'index.html');
      if (fs.existsSync(indexPath)) {
        res.sendFile(indexPath);
      } else {
        res.status(404).send('Build output not found. Run npm run build.');
      }
    });
  }

  app.listen(PORT, HOST, () => {
    console.log(`ALIA AI server listening on http://${HOST}:${PORT}`);
  });
}

startServer().catch((err) => {
  console.error('Failed to start server:', err);
  process.exit(1);
});
