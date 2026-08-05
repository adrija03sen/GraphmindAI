export type EntityType =
  | "User" | "Product" | "Device" | "Issue" | "Company" | "Person" | "Skill"
  | "Language" | "Location" | "Subscription" | "Order" | "Preference"
  | "Project" | "Technology" | "Date";

export interface GraphNode {
  id: string;
  type: EntityType | string;
  name: string;
  created_at: number;
  last_mentioned: number;
  mention_count: number;
  data: { label: string; type: string };
}

export interface GraphEdge {
  id: string;
  source: string;
  target: string;
  label: string;
  key: number;
}

export interface GraphData {
  nodes: GraphNode[];
  edges: GraphEdge[];
}

export interface PipelineStep {
  agent: string;
  output: string;
  ts: number;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  memory_hit?: boolean;
  created_entities?: { entity_type: string; name: string; relation: string }[];
  pipeline_steps?: PipelineStep[];
}

export interface Conversation {
  id: string;
  title: string;
  created_at: number;
}

export interface MemoryStats {
  total_nodes: number;
  total_edges: number;
  most_connected_node: GraphNode | null;
  recent_nodes: GraphNode[];
  top_relationships: [string, number][];
}

export interface Analytics {
  total_conversations: number;
  total_messages: number;
  graph_nodes: number;
  graph_edges: number;
  memory_hits: number;
  memory_misses: number;
  top_relationships: [string, number][];
  most_connected_node: GraphNode | null;
}
