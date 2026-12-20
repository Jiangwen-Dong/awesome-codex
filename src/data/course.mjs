// The sidebar, homepage and chapter headers use the same order.
export const chapters = [
  {
    slug: 'book/one-turn-one-tool-call',
    label: 'One Turn, One Tool Call',
    question: 'How does a shell result reach the next request?',
  },
  {
    slug: 'book/prompt-construction-and-tool-declarations',
    label: 'Prompt Construction',
    question: 'Where does the model learn which tools it can use?',
  },
  {
    slug: 'book/model-requests-and-streaming',
    label: 'Model Requests and Streaming',
    question: 'When does a piece of text become a complete message?',
  },
  {
    slug: 'book/tool-failures-and-continuation',
    label: 'Tool Failures and Continuation',
    question: 'How can a turn succeed after a tool fails?',
  },
  {
    slug: 'book/steering-an-active-turn',
    label: 'Steering an Active Turn',
    question: 'What happens to a correction sent during a command?',
  },
  {
    slug: 'book/context-compaction-and-resume',
    label: 'Context Compaction and Resume',
    question: 'What survives when you reopen a long conversation?',
  },
  {
    slug: 'book/session-history-and-memory',
    label: 'Session History and Memory',
    question: 'How can a fresh thread inherit a fact?',
  },
  {
    slug: 'book/subagent-handoffs',
    label: 'Subagent Handoffs',
    question: 'Who receives a worker’s result?',
  },
];

export const chapterNumber = (index) => String(index + 1).padStart(2, '0');
