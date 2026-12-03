export default function PrivacyPage() {
  return (
    <div className="page legal">
      <h1>Privacy Policy</h1>
      <p>
        Aru Multi-AI is a personal, self-hosted application. It runs on your
        own computer or server, and this policy describes how it handles data
        in that setup.
      </p>
      <h2>What is stored</h2>
      <ul>
        <li>Your conversations and messages, in a local database (SQLite by default).</li>
        <li>API keys you choose to save in Settings, in the same local database.</li>
        <li>Your theme preference (dark/light), in your browser's local storage.</li>
      </ul>
      <h2>What is sent where</h2>
      <p>
        When you send a message, the conversation text is sent to the AI
        provider you selected (for example Google, Groq, Anthropic, OpenAI,
        xAI, or OpenRouter) using your own API key, so that provider can
        generate a reply. Each provider's own privacy policy applies to that
        request. Nothing is sent to any other party by this app.
      </p>
      <h2>API keys</h2>
      <p>
        Your API keys stay on your machine. They are used only to call the
        matching provider's API. Never share your keys or commit them to a
        public repository.
      </p>
      <h2>Your control</h2>
      <p>
        You can delete any conversation from the sidebar, and clearing a key
        in Settings removes it from the local database. Deleting the local
        database file removes all stored conversations and keys.
      </p>
    </div>
  );
}
