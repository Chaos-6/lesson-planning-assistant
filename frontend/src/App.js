import React, { useState } from 'react';
import './App.css';
import Login from './components/Login';
import LessonForm from './components/LessonForm';
import LessonDisplay from './components/LessonDisplay';

function App() {
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [user, setUser] = useState(null);
  const [generatedLesson, setGeneratedLesson] = useState(null);

  const handleLoginSuccess = (userData) => {
    setIsLoggedIn(true);
    setUser(userData);
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    setIsLoggedIn(false);
    setUser(null);
    setGeneratedLesson(null);
  };

  const handleLessonGenerated = (lesson) => {
    setGeneratedLesson(lesson);
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>📚 Lesson Planning Assistant</h1>
        {isLoggedIn && user && (
          <div className="user-info">
            <span>Welcome, {user.display_name}!</span>
            <button onClick={handleLogout} className="logout-btn">Logout</button>
          </div>
        )}
      </header>

      <main className="App-main">
        {!isLoggedIn ? (
          <Login onLoginSuccess={handleLoginSuccess} />
        ) : !generatedLesson ? (
          <LessonForm 
            user={user} 
            onLessonGenerated={handleLessonGenerated}
          />
        ) : (
          <LessonDisplay 
            lesson={generatedLesson}
            onStartNew={() => setGeneratedLesson(null)}
          />
        )}
      </main>
    </div>
  );
}

export default App;