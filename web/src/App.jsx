import { useState, useEffect, useMemo } from 'react';
import Header from './components/Header';
import SearchBar from './components/SearchBar';
import FilterPanel from './components/FilterPanel';
import PackageCard from './components/PackageCard';
import CopyButton from './components/CopyButton';
import { scriptFor, uniquePackages } from './lib/commands';
import './App.css';

// Search and filters live in the URL so a filtered view can be shared.
function readParams() {
  const params = new URLSearchParams(window.location.search);
  const list = (key) => (params.get(key) || '').split(',').map(s => s.trim()).filter(Boolean);
  return { q: params.get('q') || '', brands: list('brand'), risks: list('risk') };
}

function writeParams({ q, brands, risks }) {
  const params = new URLSearchParams();
  if (q) params.set('q', q);
  if (brands.length) params.set('brand', brands.join(','));
  if (risks.length) params.set('risk', risks.join(','));
  const query = params.toString();
  window.history.replaceState(null, '', query ? `?${query}` : window.location.pathname);
}

function App() {
  const [packages, setPackages] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const initial = useMemo(readParams, []);
  const [searchQuery, setSearchQuery] = useState(initial.q);
  const [selectedBrands, setSelectedBrands] = useState(initial.brands);
  const [selectedRisks, setSelectedRisks] = useState(initial.risks);

  useEffect(() => {
    writeParams({ q: searchQuery, brands: selectedBrands, risks: selectedRisks });
  }, [searchQuery, selectedBrands, selectedRisks]);

  useEffect(() => {
    fetch('./data.json')
      .then(res => {
        if (!res.ok) throw new Error('Failed to load data');
        return res.json();
      })
      .then(data => {
        setPackages(data.packages || []);
        setLoading(false);
      })
      .catch(err => {
        setError(err.message);
        setLoading(false);
      });
  }, []);

  const brands = useMemo(() => {
    const brandSet = new Set();
    packages.forEach(pkg => brandSet.add(pkg.brand));
    return Array.from(brandSet).sort();
  }, [packages]);

  const filteredPackages = useMemo(() => {
    const query = searchQuery.trim().toLowerCase();
    return packages.filter(pkg => {
      const matchesSearch =
        !query ||
        pkg.package.toLowerCase().includes(query) ||
        (pkg.description && pkg.description.toLowerCase().includes(query)) ||
        (pkg.category && pkg.category.toLowerCase().includes(query));
      
      const matchesBrand = selectedBrands.length === 0 || selectedBrands.includes(pkg.brand);
      const matchesRisk = selectedRisks.length === 0 || selectedRisks.includes(pkg.risk);

      return matchesSearch && matchesBrand && matchesRisk;
    });
  }, [packages, searchQuery, selectedBrands, selectedRisks]);

  const uniqueCount = useMemo(() => uniquePackages(filteredPackages).length, [filteredPackages]);

  if (loading) {
    return (
      <div className="app">
        <Header />
        <div className="loading">Loading packages...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="app">
        <Header />
        <div className="error">Error: {error}</div>
      </div>
    );
  }

  return (
    <div className="app">
      <Header />
      
      <main className="container">
        <aside className="sidebar" aria-label="Search and filters">
          <SearchBar 
            value={searchQuery} 
            onChange={setSearchQuery} 
          />
          
          <FilterPanel
            brands={brands}
            selectedBrands={selectedBrands}
            setSelectedBrands={setSelectedBrands}
            selectedRisks={selectedRisks}
            setSelectedRisks={setSelectedRisks}
          />
        </aside>

        <div className="main-content">
          <div className="results-info">
            <span>Found {filteredPackages.length} package{filteredPackages.length !== 1 ? 's' : ''}</span>
            {filteredPackages.length > 0 && (
              <CopyButton
                text={scriptFor(filteredPackages)}
                label={`Copy commands for ${uniqueCount} package${uniqueCount !== 1 ? 's' : ''}`}
                className="secondary"
              />
            )}
          </div>

          <div className="package-grid">
            {filteredPackages.map((pkg, index) => (
              <PackageCard key={`${pkg.brand}-${pkg.package}-${index}`} package={pkg} />
            ))}
          </div>

          {filteredPackages.length === 0 && (
            <div className="no-results">
              No packages found matching your criteria.
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

export default App;
