export interface ImageAttachment {
  data: string;
  mimeType: string;
  previewUrl: string;
  name: string;
}

export interface GroundingSource {
  title: string;
  uri: string;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  image?: ImageAttachment;
  sources?: GroundingSource[];
  technicalDetails?: string;
}
