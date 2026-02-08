import React, { useState, useEffect } from 'react';
import { getStandards, generateLesson } from '../utils/api';
import './LessonForm.css';

function LessonForm({ user, onLessonGenerated }) {
  // Form state
  const [gradeLevel, setGradeLevel] = useState(user.grade_level || '');
  const [subject, setSubject] = useState(user.subject || '');
  const [standards, setStandards] = useState([]);
  const [selectedStandard, setSelectedStandard] = useState('');
  const [learningObjective, setLearningObjective] = useState('');
  const [duration, setDuration] = useState(45);
  const [studentContext, setStudentContext] = useState('');
  const [resources, setResources] = useState('');
  const [template, setTemplate] = useState('');
  
  // UI state
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [loadingStandards, setLoadingStandards] = useState(false);

  // Template options
  const templates = [
    { value: '', label: 'No Template (General Lesson)' },
    { value: 'Introducing New Concept', label: 'Introducing New Concept' },
    { value: 'Practice & Review', label: 'Practice & Review' },
    { value: 'Inquiry Investigation', label: 'Inquiry Investigation' },
    { value: 'Close Reading (ELA)', label: 'Close Reading (ELA)' },
    { value: 'Lab Experiment (Science)', label: 'Lab Experiment (Science)' },
  ];

  // Fetch standards when grade or subject changes
  useEffect(() => {
    if (gradeLevel && subject) {
      fetchStandards();
    }
  }, [gradeLevel, subject]);

  const fetchStandards = async () => {
    setLoadingStandards(true);
    try {
      const data = await getStandards(gradeLevel, subject);
      setStandards(data.standards);
      if (data.standards.length > 0) {
        setSelectedStandard(data.standards[0].code);
      }
    } catch (err) {
      console.error('Error fetching standards:', err);
      setError('Failed to load standards. Please try again.');
    } finally {
      setLoadingStandards(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const lessonData = {
        grade_level: gradeLevel,
        subject: subject,
        standard_code: selectedStandard,
        learning_objective: learningObjective,
        duration: parseInt(duration),
        student_context: studentContext || 'General education classroom',
        resources: resources ? resources.split(',').map(r => r.trim()) : ['Standard classroom materials'],
        template: template || null,
      };

      const result = await generateLesson(lessonData);
      onLessonGenerated(result);
    } catch (err) {
      console.error('Error generating lesson:', err);
      setError(err.response?.data?.detail || 'Failed to generate lesson. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="lesson-form-container">
      <div className="lesson-form-card">
        <h2>Create New Lesson Plan</h2>
        <p className="subtitle">
          Fill in the pedagogical context below. AI will generate a draft lesson plan in ~60 seconds.
        </p>

        <form onSubmit={handleSubmit}>
          {/* Grade and Subject Row */}
          <div className="form-row">
            <div className="form-group">
              <label htmlFor="gradeLevel">Grade Level *</label>
              <select
                id="gradeLevel"
                value={gradeLevel}
                onChange={(e) => setGradeLevel(e.target.value)}
                required
              >
                <option value="">Select Grade</option>
                <option value="3">Grade 3</option>
                <option value="4">Grade 4</option>
                <option value="5">Grade 5</option>
                <option value="6">Grade 6</option>
                <option value="7">Grade 7</option>
                <option value="8">Grade 8</option>
                <option value="9">Grade 9</option>
              </select>
            </div>

            <div className="form-group">
              <label htmlFor="subject">Subject *</label>
              <select
                id="subject"
                value={subject}
                onChange={(e) => setSubject(e.target.value)}
                required
              >
                <option value="">Select Subject</option>
                <option value="Math">Math</option>
                <option value="English/ELA">English/ELA</option>
                <option value="Science">Science</option>
              </select>
            </div>
          </div>

          {/* Standard Selection */}
          <div className="form-group">
            <label htmlFor="standard">Learning Standard *</label>
            {loadingStandards ? (
              <p className="loading-text">Loading standards...</p>
            ) : standards.length > 0 ? (
              <select
                id="standard"
                value={selectedStandard}
                onChange={(e) => setSelectedStandard(e.target.value)}
                required
              >
                {standards.map((standard) => (
                  <option key={standard.id} value={standard.code}>
                    {standard.code} - {standard.description}
                  </option>
                ))}
              </select>
            ) : (
              <p className="info-text">Select grade and subject to load standards</p>
            )}
          </div>

          {/* Learning Objective */}
          <div className="form-group">
            <label htmlFor="objective">Learning Objective *</label>
            <input
              id="objective"
              type="text"
              value={learningObjective}
              onChange={(e) => setLearningObjective(e.target.value)}
              placeholder="e.g., Students will understand equivalent fractions using visual models"
              required
            />
            <span className="field-hint">What should students be able to do by the end?</span>
          </div>

          {/* Duration and Template Row */}
          <div className="form-row">
            <div className="form-group">
              <label htmlFor="duration">Duration (minutes) *</label>
              <input
                id="duration"
                type="number"
                value={duration}
                onChange={(e) => setDuration(e.target.value)}
                min="15"
                max="120"
                required
              />
            </div>

            <div className="form-group">
              <label htmlFor="template">Lesson Template</label>
              <select
                id="template"
                value={template}
                onChange={(e) => setTemplate(e.target.value)}
              >
                {templates.map((t) => (
                  <option key={t.value} value={t.value}>
                    {t.label}
                  </option>
                ))}
              </select>
            </div>
          </div>

          {/* Student Context */}
          <div className="form-group">
            <label htmlFor="studentContext">Student Context</label>
            <textarea
              id="studentContext"
              value={studentContext}
              onChange={(e) => setStudentContext(e.target.value)}
              placeholder="e.g., 22 students, 3 ELL at WIDA 2-3, 2 students with IEPs for reading support"
              rows="3"
            />
            <span className="field-hint">Class size, ELL students, IEPs, special needs</span>
          </div>

          {/* Resources */}
          <div className="form-group">
            <label htmlFor="resources">Available Resources</label>
            <input
              id="resources"
              type="text"
              value={resources}
              onChange={(e) => setResources(e.target.value)}
              placeholder="e.g., Fraction bars, Whiteboard, Manipulatives"
            />
            <span className="field-hint">Comma-separated list of materials you have</span>
          </div>

          {/* Error Message */}
          {error && <div className="error-message">{error}</div>}

          {/* Submit Button */}
          <button type="submit" className="generate-btn" disabled={loading || !selectedStandard}>
            {loading ? (
              <>
                <span className="spinner"></span>
                Generating Lesson Plan... (30-60 seconds)
              </>
            ) : (
              'Generate Lesson Plan with AI'
            )}
          </button>

          <p className="disclaimer">
            ⏱️ Generation typically takes 30-60 seconds. The AI will create a structured draft
            that you'll refine with your pedagogical expertise.
          </p>
        </form>
      </div>
    </div>
  );
}

export default LessonForm;