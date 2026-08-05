import os
import io
import re
from datetime import datetime
from flask import Flask, request, jsonify, render_template, send_file
from flask_sqlalchemy import SQLAlchemy
import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import spacy

# Load SpaCy English Model for Named Entity Recognition (NER)
try:
    nlp = spacy.load("en_core_web_sm")
except Exception:
    import spacy.cli
    spacy.cli.download("en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///meeting_actions.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ---------------------------------------------------------
# DATABASE MODELS
# ---------------------------------------------------------
class Meeting(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    transcript = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    tasks = db.relationship('TaskItem', backref='meeting', lazy=True)

class TaskItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    meeting_id = db.Column(db.Integer, db.ForeignKey('meeting.id'), nullable=False)
    assignee = db.Column(db.String(100), default="Unassigned")
    task_description = db.Column(db.Text, nullable=False)
    deadline = db.Column(db.String(100), default="Not Specified")

with app.app_context():
    db.create_all()

# ---------------------------------------------------------
# UPDATED NLP ACTION ITEM EXTRACTOR LOGIC
# ---------------------------------------------------------
ACTION_KEYWORDS = ["will", "shall", "needs to", "need to", "must", "should", "assigned to", "take care of", "responsible for", "fix", "complete", "prepare"]

def extract_action_items(transcript):
    doc = nlp(transcript)
    sentences = [sent.text.strip() for sent in doc.sents]
    extracted_tasks = []

    for sent in sentences:
        sent_lower = sent.lower()
        if any(keyword in sent_lower for keyword in ACTION_KEYWORDS):
            sent_doc = nlp(sent)
            assignee = "Unassigned"
            deadline = "Not Specified"

            # 1. SpaCy NER for Person Entities
            persons = [ent.text for ent in sent_doc.ents if ent.label_ == "PERSON"]
            if persons:
                assignee = persons[0]
            else:
                # 2. Fallback Rule: Extract first capitalized word if SpaCy misses Custom Names
                words = sent.split()
                if words and words[0][0].isupper() and words[0].isalpha():
                    ignore_words = ["The", "A", "An", "Please", "Today", "Tomorrow", "Next", "Yesterday", "We", "They", "He", "She", "It"]
                    if words[0] not in ignore_words:
                        assignee = words[0]

            # 3. Extract Date/Time Entities
            dates = [ent.text for ent in sent_doc.ents if ent.label_ in ["DATE", "TIME"]]
            if dates:
                deadline = " ".join(dates)

            extracted_tasks.append({
                "assignee": assignee,
                "task": sent,
                "deadline": deadline
            })

    return extracted_tasks

# ---------------------------------------------------------
# API ENDPOINTS
# ---------------------------------------------------------

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/process-meeting', methods=['POST'])
def process_meeting():
    data = request.json
    title = data.get('title', 'Corporate Strategy Sync')
    transcript = data.get('transcript', '')

    if not transcript:
        return jsonify({'error': 'Transcript text is required'}), 400

    tasks_data = extract_action_items(transcript)

    new_meeting = Meeting(title=title, transcript=transcript)
    db.session.add(new_meeting)
    db.session.commit()

    saved_tasks = []
    speech_summary_parts = []

    for item in tasks_data:
        t = TaskItem(
            meeting_id=new_meeting.id,
            assignee=item['assignee'],
            task_description=item['task'],
            deadline=item['deadline']
        )
        db.session.add(t)
        saved_tasks.append(t)
        speech_summary_parts.append(f"{item['assignee']} has been assigned to {item['task']} with deadline {item['deadline']}.")

    db.session.commit()

    speech_text = f"Meeting {title} processed. Total {len(saved_tasks)} action items found. " + " ".join(speech_summary_parts)

    return jsonify({
        'message': 'Meeting processed successfully',
        'meeting_id': new_meeting.id,
        'title': title,
        'total_actions_found': len(saved_tasks),
        'speech_text': speech_text,
        'tasks': [{
            'id': t.id,
            'assignee': t.assignee,
            'task': t.task_description,
            'deadline': t.deadline
        } for t in saved_tasks]
    }), 201


@app.route('/api/meetings', methods=['GET'])
def get_meetings():
    meetings = Meeting.query.order_by(Meeting.created_at.desc()).all()
    output = []
    for m in meetings:
        tasks = [{
            'assignee': t.assignee,
            'task': t.task_description,
            'deadline': t.deadline
        } for t in m.tasks]
        output.append({
            'id': m.id,
            'title': m.title,
            'created_at': m.created_at.strftime("%Y-%m-%d %H:%M"),
            'task_count': len(tasks),
            'tasks': tasks
        })
    return jsonify(output)


# ---------------------------------------------------------
# NLP MEETING CHATBOT API
# ---------------------------------------------------------
@app.route('/api/chat', methods=['POST'])
def chat_meeting():
    data = request.json
    meeting_id = data.get('meeting_id')
    user_query = data.get('query', '').lower()

    if not meeting_id:
        return jsonify({'response': 'Please process or select a meeting first.'})

    meeting = Meeting.query.get(meeting_id)
    if not meeting:
        return jsonify({'response': 'Meeting record not found.'})

    matched_tasks = []
    for t in meeting.tasks:
        if t.assignee.lower() in user_query or any(w in t.task_description.lower() for w in user_query.split()):
            matched_tasks.append(f"{t.assignee} is assigned to {t.task_description} with deadline {t.deadline}")

    if matched_tasks:
        reply = "Here are the matching action items: " + ". ".join(list(set(matched_tasks)))
    else:
        reply = f"Meeting Transcript Overview: {meeting.transcript[:150]}"

    return jsonify({'response': reply})


# ---------------------------------------------------------
# BULK DELETE API ENDPOINT
# ---------------------------------------------------------
@app.route('/api/meetings/bulk-delete', methods=['POST'])
def bulk_delete_meetings():
    data = request.json
    meeting_ids = data.get('ids', [])

    if not meeting_ids:
        return jsonify({'error': 'No meeting IDs provided'}), 400

    TaskItem.query.filter(TaskItem.meeting_id.in_(meeting_ids)).delete(synchronize_session=False)
    Meeting.query.filter(Meeting.id.in_(meeting_ids)).delete(synchronize_session=False)
    
    db.session.commit()
    return jsonify({'message': f'{len(meeting_ids)} meetings deleted successfully'}), 200


# ---------------------------------------------------------
# REPORT GENERATION MODULES
# ---------------------------------------------------------

@app.route('/api/report/pdf/<int:meeting_id>', methods=['GET'])
def export_pdf(meeting_id):
    meeting = Meeting.query.get_or_404(meeting_id)
    
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    
    p.setFont("Helvetica-Bold", 16)
    p.drawString(50, 750, f"Minutes of Meeting (MoM): {meeting.title}")
    p.setFont("Helvetica", 10)
    p.drawString(50, 735, f"Date Processed: {meeting.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
    p.line(50, 725, 550, 725)

    p.setFont("Helvetica-Bold", 12)
    p.drawString(50, 700, "Meeting Transcript Summary:")
    p.setFont("Helvetica", 9)
    
    snippet = meeting.transcript[:300] + ("..." if len(meeting.transcript) > 300 else "")
    p.drawString(50, 680, snippet)

    p.setFont("Helvetica-Bold", 12)
    p.drawString(50, 630, "Extracted Action Items & Work Orders:")
    
    y = 600
    p.setFont("Helvetica-Bold", 10)
    p.drawString(50, y, "Assignee")
    p.drawString(150, y, "Task Description")
    p.drawString(450, y, "Deadline")
    p.line(50, y - 5, 550, y - 5)
    
    y -= 20
    p.setFont("Helvetica", 9)
    for task in meeting.tasks:
        if y < 80:
            p.showPage()
            y = 750
        
        task_text = (task.task_description[:50] + '..') if len(task.task_description) > 50 else task.task_description
        p.drawString(50, y, task.assignee)
        p.drawString(150, y, task_text)
        p.drawString(450, y, task.deadline)
        y -= 20

    p.showPage()
    p.save()
    
    buffer.seek(0)
    return send_file(
        buffer,
        mimetype='application/pdf',
        download_name=f"MoM_Meeting_{meeting.id}.pdf",
        as_attachment=True
    )


@app.route('/api/report/excel/<int:meeting_id>', methods=['GET'])
def export_excel(meeting_id):
    meeting = Meeting.query.get_or_404(meeting_id)
    
    data = [{
        'Meeting ID': meeting.id,
        'Meeting Title': meeting.title,
        'Assignee': t.assignee,
        'Action Item': t.task_description,
        'Deadline': t.deadline,
        'Logged Date': meeting.created_at
    } for t in meeting.tasks]

    df = pd.DataFrame(data)
    
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Action Items')
    
    output.seek(0)
    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        download_name=f"Tasks_Meeting_{meeting.id}.xlsx",
        as_attachment=True
    )


if __name__ == '__main__':
    app.run(debug=True, port=5000)