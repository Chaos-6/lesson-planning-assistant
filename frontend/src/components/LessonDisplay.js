import React, { useState } from 'react';
import { saveLesson, exportDocx } from '../utils/api';
import './LessonDisplay.css';

function LessonDisplay({ lesson, onStartNew }) {
  const [saving, setSaving] = useState(false);
  const [exporting, setExporting] = useState(false);
  const [saveMessage, setSaveMessage] = useState('');

  const handleSave = async () => {
    setSaving(true);
    setSaveMessage('');

    try {
      const lessonData = {
        grade_level: lesson.lesson_plan.grade_level,
        subject: lesson.lesson_plan.subject,
        standard_code: lesson.lesson_plan.standard_code,
        learning_objective: 'Generated lesson plan',
        duration: lesson.lesson_plan.duration,
        lesson_content: lesson.lesson_plan.lesson_text,
      };

      await saveLesson(lessonData);
      setSaveMessage('✓ Lesson saved successfully!');
      
      setTimeout(() => setSaveMessage(''), 3000);
    } catch (err) {
      console.error('Error saving lesson:', err);
      setSaveMessage('✗ Failed to save lesson');
    } finally {
      setSaving(false);
    }
  };

  const handleExport = async () => {
    setExporting(true);

    try {
      // For prototype, we'll create a simple download
      // In production, you'd call the export API with a saved lesson ID
      const blob = new Blob([lesson.lesson_plan.lesson_text], { type: 'text/plain' });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `lesson_plan_${lesson.lesson_plan.grade_level}_${lesson.lesson_plan.subject}.txt`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err) {
      console.error('Error exporting lesson:', err);
      alert('Failed to export lesson');
    } finally {
      setExporting(false);
    }
  };

  const formatLessonText = (text) => {
    // Split by double newlines to create sections
    return text.split('\n\n').map((section, index) => {
      // Check if this is a heading (all caps or starts with common headings)
      const isHeading = section.match(/^[A-Z\s]+:/) || 
                       section.match(/^(LEARNING OBJECTIVE|MATERIALS|LESSON SEQUENCE|ASSESSMENT|DIFFERENTIATION|EXTENSION|TEACHER NOTES|WORKSHEET)/);
      
      if (isHeading) {
        return <h3 key={index} className="section-heading">{section}</h3>;
      } else {
        // Regular paragraph - preserve line breaks
        return (
          <p key={index} className="section-content">
            {section.split('\n').map((line, i) => (
              <React.Fragment key={i}>
                {line}
                {i < section.split('\n').length - 1 && <br />}
              </React.Fragment>
            ))}
          </p>
        );
      }
    });
  };

  return (
    <div className="lesson-display-container">
      <div className="lesson-display-header">
        <div className="header-info">
          <h2>Generated Lesson Plan</h2>
          <div className="lesson-meta">
            <span className="meta-item">
              📚 Grade {lesson.lesson_plan.grade_level} {lesson.lesson_plan.subject}
            </span>
            <span className="meta-item">
              ⏱️ {lesson.lesson_plan.duration} minutes
            </span>
            <span className="meta-item">
              🎯 {lesson.lesson_plan.standard_code}
            </span>
            <span className="meta-item success">
              ✓ Generated in {lesson.generation_time_seconds}s
            </span>
          </div>
        </div>

        <div className="header-actions">
          <button onClick={handleSave} className="btn btn-save" disabled={saving}>
            {saving ? 'Saving...' : '💾 Save Lesson'}
          </button>
          <button onClick={handleExport} className="btn btn-export" disabled={exporting}>
            {exporting ? 'Exporting...' : '📄 Export as Text'}
          </button>
          <button onClick={onStartNew} className="btn btn-new">
            ➕ Create New
          </button>
        </div>
      </div>

      {saveMessage && (
        <div className={`save-message ${saveMessage.includes('✓') ? 'success' : 'error'}`}>
          {saveMessage}
        </div>
      )}

      <div className="refinement-notice">
        <h3>📝 4-Pass Refinement Workflow</h3>
        <p>This is a <strong>draft foundation</strong> generated in {lesson.generation_time_seconds} seconds. 
        Follow the 4-Pass Framework to refine it:</p>
        <ol>
          <li><strong>Pass 1:</strong> Review structure and timing (5-10 min)</li>
          <li><strong>Pass 2:</strong> Customize for your students (15-20 min)</li>
          <li><strong>Pass 3:</strong> Add your teaching style (15-20 min)</li>
          <li><strong>Pass 4:</strong> Final polish and materials prep (10-15 min)</li>
        </ol>
        <p className="total-time">⏱️ <strong>Total refinement time: 45-70 minutes</strong> (vs. 3-5 hours from scratch)</p>
      </div>

      <div className="lesson-content-card">
        <div className="lesson-content">
          {formatLessonText(lesson.lesson_plan.lesson_text)}
        </div>
      </div>

      <div className="lesson-footer">
        <p className="disclaimer">
          ⚠️ <strong>Important:</strong> This AI-generated draft is a starting point (~75% usable). 
          You must review and customize it based on your classroom context, teaching style, and students' needs.
        </p>
      </div>
    </div>
  );
}

export default LessonDisplay;