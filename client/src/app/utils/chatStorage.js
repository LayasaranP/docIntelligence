const STORAGE_KEY = "chatbot_test_sessions";
const CHAT_UPDATE_EVENT = "chat_sessions_updated";

export const INITIAL_SESSIONS = [
  {
    id: "session-1",
    title: "Remote Work Policy Inquiry",
    createdAt: "2026-07-20T20:30:00.000Z",
    model: "ChatGPT",
    temperature: 0.7,
    ragEnabled: true,
    pinned: true,
    messages: [
      {
        id: "m1",
        role: "user",
        text: "What is our updated policy on remote work and hardware reimbursement for 2024?",
        timestamp: "8:30 PM",
      },
      {
        id: "m2",
        role: "assistant",
        text: "Based on the 2024 Employee Handbook, employees are permitted to work remotely up to 3 days per week (hybrid model).\n\nFor hardware reimbursement, full-time employees are eligible for a one-time stipend of $1,000 to cover home office equipment, including monitors, ergonomic chairs, and desks. This stipend renews every 3 years.",
        timestamp: "8:31 PM",
        citation: "employee_handbook_2024.pdf",
      },
      {
        id: "m3",
        role: "user",
        text: "Does this apply to contractors as well?",
        timestamp: "8:32 PM",
      },
      {
        id: "m4",
        role: "assistant",
        text: "Contractors are eligible for the remote work policy depending on project requirements; however, equipment stipends are reserved for full-time W2 employees. Please check contractor_policy_v2.pdf for specific vendor equipment guidelines.",
        timestamp: "8:33 PM",
        citation: "contractor_policy_v2.pdf",
      },
    ],
  },
  {
    id: "session-2",
    title: "API Rate Limiting Test",
    createdAt: "2026-07-19T14:15:00.000Z",
    model: "GEMINI",
    temperature: 0.3,
    ragEnabled: false,
    pinned: false,
    messages: [
      {
        id: "m21",
        role: "user",
        text: "What are the rate limits for the document extraction endpoint?",
        timestamp: "2:15 PM",
      },
      {
        id: "m22",
        role: "assistant",
        text: "The standard Tier 1 API keys have a rate limit of 60 requests per minute and 10,000 tokens per minute. Tier 2 Enterprise keys support up to 500 requests per minute.",
        timestamp: "2:15 PM",
      },
    ],
  },
  {
    id: "session-3",
    title: "Financial Compliance Audit Review",
    createdAt: "2026-07-18T09:45:00.000Z",
    model: "XAI",
    temperature: 0.2,
    ragEnabled: true,
    pinned: true,
    messages: [
      {
        id: "m31",
        role: "user",
        text: "Summarize section 4.2 of the Q2 Financial Audit Report.",
        timestamp: "9:45 AM",
      },
      {
        id: "m32",
        role: "assistant",
        text: "Section 4.2 highlights regulatory compliance standards across international data centers. Key highlights include 99.99% data integrity compliance and zero high-severity vulnerabilities identified during Q2.",
        timestamp: "9:46 AM",
        citation: "Q2_financial_audit_2024.pdf",
      },
    ],
  },
];

const dispatchUpdateEvent = () => {
  if (typeof window !== "undefined") {
    window.dispatchEvent(new CustomEvent(CHAT_UPDATE_EVENT));
  }
};

export const getChatSessions = () => {
  if (typeof window === "undefined") return INITIAL_SESSIONS;
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    // Key present means user data (including intentionally empty history after clear)
    if (saved !== null) {
      const parsed = JSON.parse(saved);
      if (Array.isArray(parsed)) {
        return parsed;
      }
    }
  } catch (e) {
    console.error("Error reading chat sessions from localStorage:", e);
  }
  return INITIAL_SESSIONS;
};

/** Seed demo sessions into localStorage on first visit so History and Playground stay in sync. */
export const ensureChatSessionsSeeded = () => {
  if (typeof window === "undefined") return INITIAL_SESSIONS;
  try {
    if (localStorage.getItem(STORAGE_KEY) === null) {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(INITIAL_SESSIONS));
      return INITIAL_SESSIONS;
    }
  } catch (e) {
    console.error("Error seeding chat sessions:", e);
  }
  return getChatSessions();
};

export const getChatSessionById = (id) => {
  if (!id) return null;
  return getChatSessions().find((s) => s.id === id) || null;
};

export const saveChatSessions = (sessions) => {
  if (typeof window === "undefined") return;
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(sessions));
    dispatchUpdateEvent();
  } catch (e) {
    console.error("Error saving chat sessions to localStorage:", e);
  }
};

export const createChatSession = (sessionData) => {
  const sessions = getChatSessions();
  const newSession = {
    id: `session-${Date.now()}`,
    title: sessionData.title || "New Test Chat",
    createdAt: new Date().toISOString(),
    model: sessionData.model || "ChatGPT",
    temperature: sessionData.temperature ?? 0.7,
    ragEnabled: sessionData.ragEnabled ?? true,
    pinned: false,
    messages: sessionData.messages || [],
  };
  const updated = [newSession, ...sessions];
  saveChatSessions(updated);
  return newSession;
};

export const updateChatSession = (id, updates) => {
  const sessions = getChatSessions();
  const updated = sessions.map((s) => (s.id === id ? { ...s, ...updates } : s));
  saveChatSessions(updated);
};

export const deleteChatSession = (id) => {
  const sessions = getChatSessions();
  const updated = sessions.filter((s) => s.id !== id);
  saveChatSessions(updated);
  return updated;
};

export const togglePinSession = (id) => {
  const sessions = getChatSessions();
  const updated = sessions.map((s) => (s.id === id ? { ...s, pinned: !s.pinned } : s));
  saveChatSessions(updated);
  return updated;
};

export const clearAllSessions = () => {
  saveChatSessions([]);
  return [];
};

export { CHAT_UPDATE_EVENT };
