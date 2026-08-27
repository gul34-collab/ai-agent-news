import React, { useState, useEffect, useCallback } from 'react';
import Navbar from './components/Navbar';
import Hero from './components/Hero';
import CategoryPills from './components/CategoryPills';
import NewsGrid from './components/NewsGrid';
import AIChat from './components/AIChat';
import AISummaryModal from './components/AISummaryModal';
import AdPlaceholder from './components/AdPlaceholder';
import Footer from './components/Footer';
import { newsApi } from './services/newsApi';
import { ThemeProvider } from './context/ThemeContext';

function MainApp() {
  const [activeCategory, setActiveCategory] = useState('all');
  const [searchQuery, setSearchQuery] = useState('');
  const [articles, setArticles] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [summarizingArticle, setSummarizingArticle] = useState(null);

  const fetchNews = useCallback(async () => {
    setLoading(true);
    setError(null);

    try {
      let data;
      const cleanSearch = searchQuery?.trim() || '';
      if (cleanSearch) {
        data = await newsApi.searchNews(cleanSearch);
      } else if (!activeCategory || activeCategory === 'all' || activeCategory === 'latest') {
        data = await newsApi.getLatestNews();
      } else {
        data = await newsApi.getCategoryNews(activeCategory);
      }

      setArticles(data.articles || []);
    } catch (err) {
      setError(err.message || 'Unable to load news right now. Please try again.');
    } finally {
      setLoading(false);
    }
  }, [activeCategory, searchQuery]);

  useEffect(() => {
    fetchNews();
  }, [fetchNews]);

  const handleSelectCategory = (catId) => {
    setSearchQuery('');
    setActiveCategory(catId || 'all');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleSearch = (query) => {
    const clean = query?.trim() || '';
    setSearchQuery(clean);
    if (!clean) {
      setActiveCategory('all');
    } else {
      setActiveCategory('');
    }
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleOpenSearchModal = () => {
    // Focus or scroll to the hero search input
    const heroInput = document.querySelector('input[aria-label="Search news"]');
    if (heroInput) {
      heroInput.focus();
      heroInput.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
  };

  return (
    <div className="min-h-screen flex flex-col bg-white dark:bg-navy-950 text-slate-900 dark:text-slate-100 transition-colors duration-200">
      
      {/* 1. Navbar */}
      <Navbar
        activeCategory={activeCategory}
        onSelectCategory={handleSelectCategory}
        onOpenSearch={handleOpenSearchModal}
      />

      {/* 2. Hero Section */}
      <Hero
        onSearch={handleSearch}
        currentQuery={searchQuery}
        loading={loading}
      />

      {/* 3. Main Content Container */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 pt-5 pb-12">
        
        {/* Top Ad Container */}
        <AdPlaceholder className="mb-5" />

        {/* Category Pills Bar */}
        <div className="mb-6 pb-2 border-b border-slate-100 dark:border-slate-800">
          <CategoryPills
            activeCategory={activeCategory}
            onSelectCategory={handleSelectCategory}
          />
        </div>

        {/* Responsive Two-Column Layout (Desktop) / One-Column (Mobile) */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
          
          {/* Left Column: News Feed (8 cols on desktop) */}
          <div className="lg:col-span-8 space-y-6">
            <NewsGrid
              articles={articles}
              loading={loading}
              error={error}
              onRetry={fetchNews}
              onSummarize={(article) => setSummarizingArticle(article)}
              categoryName={activeCategory}
              searchQuery={searchQuery}
            />
          </div>

          {/* Right Column: AI Assistant (4 cols on desktop, appears below on mobile) */}
          <div className="lg:col-span-4 space-y-6">
            <AIChat />
            
            {/* Sidebar Ad Placeholder */}
            <AdPlaceholder variant="sidebar" />
          </div>

        </div>

      </main>

      {/* 4. AI Summary Modal */}
      {summarizingArticle && (
        <AISummaryModal
          article={summarizingArticle}
          onClose={() => setSummarizingArticle(null)}
        />
      )}

      {/* 5. Footer */}
      <Footer onSelectCategory={handleSelectCategory} />

    </div>
  );
}

export default function App() {
  return (
    <ThemeProvider>
      <MainApp />
    </ThemeProvider>
  );
}
