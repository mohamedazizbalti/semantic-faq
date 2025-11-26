import { useState } from 'react';
import { Upload, MessageSquare, CheckCircle } from 'lucide-react';
import FileUpload from './components/FileUpload';
import QueryFAQ from './components/QueryFAQ';

function App() {
  const [activeTab, setActiveTab] = useState<'upload' | 'query'>('upload');
  const [isInitialized, setIsInitialized] = useState(false);

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100">
      <div className="container mx-auto px-4 py-8 max-w-4xl">
        <header className="text-center mb-8">
          <h1 className="text-4xl font-bold text-slate-800 mb-2">FAQ RAG System</h1>
          <p className="text-slate-600">Upload your FAQ data and query with AI-powered semantic search</p>
        </header>

        <div className="bg-white rounded-lg shadow-lg overflow-hidden">
          <div className="flex border-b border-slate-200">
            <button
              onClick={() => setActiveTab('upload')}
              className={`flex-1 py-4 px-6 font-medium transition-colors flex items-center justify-center gap-2 ${
                activeTab === 'upload'
                  ? 'bg-blue-50 text-blue-600 border-b-2 border-blue-600'
                  : 'text-slate-600 hover:bg-slate-50'
              }`}
            >
              <Upload className="w-5 h-5" />
              Initialize FAQ
            </button>
            <button
              onClick={() => setActiveTab('query')}
              className={`flex-1 py-4 px-6 font-medium transition-colors flex items-center justify-center gap-2 ${
                activeTab === 'query'
                  ? 'bg-blue-50 text-blue-600 border-b-2 border-blue-600'
                  : 'text-slate-600 hover:bg-slate-50'
              }`}
            >
              <MessageSquare className="w-5 h-5" />
              Query FAQ
            </button>
          </div>

          <div className="p-6">
            {isInitialized && (
              <div className="mb-4 p-3 bg-green-50 border border-green-200 rounded-lg flex items-center gap-2 text-green-700">
                <CheckCircle className="w-5 h-5" />
                <span className="text-sm font-medium">FAQ system initialized successfully!</span>
              </div>
            )}

            {activeTab === 'upload' ? (
              <FileUpload onSuccess={() => setIsInitialized(true)} />
            ) : (
              <QueryFAQ />
            )}
          </div>
        </div>

        <footer className="mt-8 text-center text-slate-500 text-sm">
          <p>Powered by RAG, Qdrant, Redis Cache & LangChain</p>
        </footer>
      </div>
    </div>
  );
}

export default App;
