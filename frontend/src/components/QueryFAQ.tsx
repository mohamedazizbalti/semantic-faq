import { useState } from 'react';
import { Send, Loader2, AlertCircle, Sparkles } from 'lucide-react';

export default function QueryFAQ() {
  const [question, setQuestion] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [response, setResponse] = useState<{ response: string; source: string } | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!question.trim()) {
      setError('Please enter a question');
      return;
    }

    setLoading(true);
    setError(null);
    setResponse(null);

    try {
      console.log('Submitting question:', question);
      console.log('Encoded question:', encodeURIComponent(question));
      const res = await fetch(
        `http://0.0.0.0:8000/query-faq?question=${encodeURIComponent(question)}`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
        }
      );

      if (!res.ok) {
        const errorData = await res.json();
        throw new Error(errorData.detail || 'Failed to query FAQ');
      }

      const data = await res.json();
      setResponse(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h2 className="text-2xl font-semibold text-slate-800 mb-4">Ask a Question</h2>
      <p className="text-slate-600 mb-6">
        Query your FAQ knowledge base using natural language. The system uses semantic search and caching for fast responses.
      </p>

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-2">
            Your Question
          </label>
          <div className="relative">
            <textarea
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              className="w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
              rows={4}
              placeholder="e.g., What are your business hours?"
            />
          </div>
        </div>

        <button
          type="submit"
          disabled={loading || !question.trim()}
          className="w-full py-3 px-6 bg-blue-600 text-white font-medium rounded-lg
            hover:bg-blue-700 focus:ring-4 focus:ring-blue-200
            disabled:bg-slate-300 disabled:cursor-not-allowed
            transition-colors flex items-center justify-center gap-2"
        >
          {loading ? (
            <>
              <Loader2 className="w-5 h-5 animate-spin" />
              Searching...
            </>
          ) : (
            <>
              <Send className="w-5 h-5" />
              Ask Question
            </>
          )}
        </button>
      </form>

      {error && (
        <div className="mt-6 p-4 bg-red-50 border border-red-200 rounded-lg flex items-start gap-3">
          <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
          <div>
            <p className="font-medium text-red-800">Error</p>
            <p className="text-sm text-red-700">{error}</p>
          </div>
        </div>
      )}

      {response && (
        <div className="mt-6 space-y-4">
          <div className="p-5 bg-blue-50 border border-blue-200 rounded-lg">
            <div className="flex items-center gap-2 mb-3">
              <Sparkles className="w-5 h-5 text-blue-600" />
              <h3 className="font-semibold text-blue-900">Answer</h3>
              <span className={`ml-auto text-xs px-2 py-1 rounded-full font-medium ${
                response.source === 'cache'
                  ? 'bg-green-100 text-green-700'
                  : 'bg-purple-100 text-purple-700'
              }`}>
                {response.source === 'cache' ? 'From Cache' : 'From LLM'}
              </span>
            </div>
            <p className="text-slate-700 leading-relaxed whitespace-pre-wrap">
              {response.response}
            </p>
          </div>

          <button
            onClick={() => {
              setQuestion('');
              setResponse(null);
              setError(null);
            }}
            className="text-sm text-blue-600 hover:text-blue-700 font-medium"
          >
            Ask another question
          </button>
        </div>
      )}
    </div>
  );
}
