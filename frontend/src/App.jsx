import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import ProblemList from './components/ProblemList';
import WorkspacePage from './components/WorkspacePage';
import './App.css';

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <div className="app-root">
          <Routes>
            <Route path="/" element={<ProblemList />} />
            <Route path="/problems/:slug" element={<WorkspacePage />} />
          </Routes>
        </div>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;
