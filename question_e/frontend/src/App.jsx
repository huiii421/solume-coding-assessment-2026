import { NavLink, Route, Routes } from "react-router-dom";
import SummaryPage from "./pages/SummaryPage";
import AnalysisPage from "./pages/AnalysisPage";

function App() {
  return (
    <div className="app-shell">
      <header className="app-header">
        <div>
          <p className="eyebrow">CMS Dialysis Dataset</p>
          <h1>Facility Mortality Dashboard</h1>
        </div>
        <nav className="nav-tabs">
          <NavLink to="/" end className={({ isActive }) => (isActive ? "tab active" : "tab")}>
            Summary
          </NavLink>
          <NavLink
            to="/analysis"
            className={({ isActive }) => (isActive ? "tab active" : "tab")}
          >
            Analysis
          </NavLink>
        </nav>
      </header>

      <main className="page-content">
        <Routes>
          <Route path="/" element={<SummaryPage />} />
          <Route path="/analysis" element={<AnalysisPage />} />
        </Routes>
      </main>
    </div>
  );
}

export default App;
