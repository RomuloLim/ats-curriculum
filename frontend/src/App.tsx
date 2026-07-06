import { NavLink, Route, Routes } from "react-router-dom";
import "./App.css";
import { GeneratorPage } from "./pages/GeneratorPage";
import { ValidatorPage } from "./pages/ValidatorPage";

function App() {
  return (
    <div className="app">
      <nav className="top-nav">
        <span className="brand">ATS Curriculum</span>
        <NavLink to="/" end className={({ isActive }) => (isActive ? "active" : "")}>
          Generator
        </NavLink>
        <NavLink to="/validator" className={({ isActive }) => (isActive ? "active" : "")}>
          Validator
        </NavLink>
      </nav>
      <main>
        <Routes>
          <Route path="/" element={<GeneratorPage />} />
          <Route path="/validator" element={<ValidatorPage />} />
        </Routes>
      </main>
    </div>
  );
}

export default App;
