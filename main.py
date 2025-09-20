import streamlit as st
import pandas as pd
import re
from PyPDF2 import PdfReader
import docx
from datetime import datetime
import base64
from io import BytesIO

# Page configuration
st.set_page_config(
    page_title="🚀 Ultimate Resume Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin: 0.5rem 0;
    }
    .skill-tag {
        background: linear-gradient(45deg, #4CAF50, #45a049);
        color: white;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        display: inline-block;
        margin: 0.2rem;
        font-size: 0.9rem;
    }
    .warning-tag {
        background: linear-gradient(45deg, #ff9800, #f57c00);
        color: white;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        display: inline-block;
        margin: 0.2rem;
        font-size: 0.9rem;
    }
    .success-tag {
        background: linear-gradient(45deg, #4CAF50, #45a049);
        color: white;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        display: inline-block;
        margin: 0.2rem;
        font-size: 0.9rem;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: #f0f2f6;
        border-radius: 4px 4px 0px 0px;
        gap: 1px;
        padding-left: 20px;
        padding-right: 20px;
    }
    .stTabs [aria-selected="true"] {
        background-color: #667eea;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# --------- Helper Functions ----------
def extract_text_from_pdf(uploaded_file):
    try:
        reader = PdfReader(uploaded_file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        return text
    except Exception as e:
        st.error(f"Error reading PDF: {str(e)}")
        return ""

def extract_text_from_docx(uploaded_file):
    try:
        doc = docx.Document(uploaded_file)
        text = "\n".join([para.text for para in doc.paragraphs])
        return text
    except Exception as e:
        st.error(f"Error reading DOCX: {str(e)}")
        return ""

def extract_contact_info(text):
    # Email pattern
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    emails = re.findall(email_pattern, text)
    
    # Phone pattern (various formats)
    phone_pattern = r'(\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})'
    phones = re.findall(phone_pattern, text)
    phones = [''.join(phone) for phone in phones]
    
    # LinkedIn pattern
    linkedin_pattern = r'(?:https?://)?(?:www\.)?linkedin\.com/in/[a-zA-Z0-9-]+/?'
    linkedin = re.findall(linkedin_pattern, text)
    
    return emails, phones, linkedin

def extract_education(text):
    education_keywords = [
        r'bachelor[s]?\s+of\s+science', r'bachelor[s]?\s+of\s+arts', r'bachelor[s]?\s+of\s+engineering',
        r'master[s]?\s+of\s+science', r'master[s]?\s+of\s+arts', r'master[s]?\s+of\s+business',
        r'phd', r'doctorate', r'certificate', r'diploma', r'associate[s]?\s+degree',
        r'b\.s\.', r'b\.a\.', r'm\.s\.', r'm\.a\.', r'mba', r'ph\.d\.'
    ]
    
    found_education = []
    for pattern in education_keywords:
        matches = re.findall(pattern, text, re.IGNORECASE)
        found_education.extend(matches)
    
    return list(set(found_education))

def extract_experience(text):
    # Look for years of experience patterns
    exp_patterns = [
        r'(\d+)\+?\s*years?\s+of\s+experience',
        r'(\d+)\+?\s*years?\s+experience',
        r'(\d+)\+?\s*years?\s+in\s+',
        r'(\d+)\+?\s*years?\s+working\s+with'
    ]
    
    years = []
    for pattern in exp_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        years.extend([int(match) for match in matches])
    
    return max(years) if years else 0

def extract_skills(text):
    # Comprehensive skill categories
    skill_categories = {
        "Programming Languages": [
            "Python", "Java", "JavaScript", "TypeScript", "C++", "C#", "Go", "Rust", "Swift", "Kotlin",
            "PHP", "Ruby", "Scala", "R", "MATLAB", "Perl", "Shell", "Bash", "PowerShell"
        ],
        "Web Technologies": [
            "HTML", "CSS", "React", "Angular", "Vue.js", "Node.js", "Express.js", "Django", "Flask",
            "Spring", "ASP.NET", "jQuery", "Bootstrap", "SASS", "LESS", "Webpack", "Babel"
        ],
        "Databases": [
            "MySQL", "PostgreSQL", "MongoDB", "Redis", "Oracle", "SQLite", "Cassandra", "DynamoDB",
            "Elasticsearch", "Neo4j", "Firebase", "Supabase"
        ],
        "Cloud & DevOps": [
            "AWS", "Azure", "Google Cloud", "Docker", "Kubernetes", "Jenkins", "GitLab CI", "GitHub Actions",
            "Terraform", "Ansible", "Chef", "Puppet", "Vagrant", "Vagrant"
        ],
        "Data Science & AI": [
            "Machine Learning", "Deep Learning", "TensorFlow", "PyTorch", "Scikit-learn", "Pandas", "NumPy",
            "Matplotlib", "Seaborn", "Jupyter", "Apache Spark", "Hadoop", "Tableau", "Power BI"
        ],
        "Mobile Development": [
            "React Native", "Flutter", "Xamarin", "Ionic", "Cordova", "Android Studio", "Xcode"
        ],
        "Tools & Others": [
            "Git", "GitHub", "GitLab", "Bitbucket", "Jira", "Confluence", "Slack", "Trello", "Asana",
            "Figma", "Adobe Creative Suite", "Photoshop", "Illustrator", "Sketch"
        ]
    }
    
    found_skills = {}
    for category, skills in skill_categories.items():
        category_skills = []
        for skill in skills:
            if re.search(r'\b' + re.escape(skill) + r'\b', text, re.IGNORECASE):
                category_skills.append(skill)
        if category_skills:
            found_skills[category] = category_skills
    
    return found_skills

def calculate_ats_score(text, job_keywords=None):
    """Calculate ATS (Applicant Tracking System) compatibility score"""
    score = 0
    max_score = 100
    
    # Basic checks
    if len(text) > 100: score += 10  # Has content
    if re.search(r'\b\w+@\w+\.\w+\b', text): score += 10  # Has email
    if re.search(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', text): score += 10  # Has phone
    if re.search(r'linkedin\.com', text, re.IGNORECASE): score += 5  # Has LinkedIn
    
    # Skills section
    if re.search(r'skills?', text, re.IGNORECASE): score += 10
    if re.search(r'experience', text, re.IGNORECASE): score += 10
    if re.search(r'education', text, re.IGNORECASE): score += 10
    
    # Formatting checks
    if re.search(r'\b\d{4}\b', text): score += 5  # Has years
    if re.search(r'[A-Z][a-z]+\s+[A-Z][a-z]+', text): score += 5  # Has proper names
    
    # Job-specific keywords (if provided)
    if job_keywords:
        keyword_matches = sum(1 for keyword in job_keywords if re.search(keyword, text, re.IGNORECASE))
        score += min(keyword_matches * 2, 25)  # Max 25 points for keywords
    
    return min(score, max_score)

def generate_improvement_suggestions(text, skills_found, ats_score):
    suggestions = []
    
    if ats_score < 70:
        suggestions.append("🔧 Improve ATS compatibility by adding more keywords and formatting")
    
    if len(text.split()) < 200:
        suggestions.append("📝 Add more detailed descriptions to your experience and achievements")
    
    if not any('experience' in text.lower() for text in [text]):
        suggestions.append("💼 Add a clear 'Experience' or 'Work History' section")
    
    if not any('education' in text.lower() for text in [text]):
        suggestions.append("�� Add an 'Education' section")
    
    if len(skills_found) < 5:
        suggestions.append("🛠️ Add more relevant skills to your resume")
    
    if not re.search(r'\b\w+@\w+\.\w+\b', text):
        suggestions.append("�� Add your email address")
    
    if not re.search(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', text):
        suggestions.append("📞 Add your phone number")
    
    return suggestions

# --------- Main App ----------
def main():
    # Header
    st.markdown('<h1 class="main-header">🚀 Ultimate Resume Analyzer</h1>', unsafe_allow_html=True)
    st.markdown("### Upload your resume and get comprehensive insights, ATS optimization tips, and career guidance! 💼✨")
    
    # Sidebar for additional options
    with st.sidebar:
        st.header("⚙️ Analysis Options")
        
        # Job-specific analysis
        st.subheader("🎯 Target Job Analysis")
        job_title = st.text_input("Target Job Title (optional)", placeholder="e.g., Software Engineer")
        job_keywords = st.text_area("Key Skills/Keywords (optional)", 
                                  placeholder="Enter keywords separated by commas\ne.g., Python, Machine Learning, AWS")
        
        if job_keywords:
            job_keywords = [kw.strip() for kw in job_keywords.split(',') if kw.strip()]
        
        st.subheader("📊 Analysis Settings")
        show_raw_text = st.checkbox("Show extracted text", value=False)
        detailed_analysis = st.checkbox("Detailed analysis", value=True)
        
        st.markdown("---")
        st.markdown("### 💡 Tips")
        st.info("• Upload PDF or DOCX files\n• Include relevant keywords\n• Use clear section headers\n• Keep formatting simple")
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        uploaded_file = st.file_uploader(
            "📁 Upload Your Resume", 
            type=["pdf", "docx"],
            help="Supported formats: PDF, DOCX"
        )
    
    with col2:
        if uploaded_file is not None:
            st.success(f"✅ File uploaded: {uploaded_file.name}")
            file_size = len(uploaded_file.getvalue()) / 1024  # KB
            st.metric("File Size", f"{file_size:.1f} KB")
    
    if uploaded_file is not None:
        # Extract text
        with st.spinner("🔍 Analyzing your resume..."):
            if uploaded_file.type == "application/pdf":
                resume_text = extract_text_from_pdf(uploaded_file)
            else:
                resume_text = extract_text_from_docx(uploaded_file)
        
        if not resume_text.strip():
            st.error("❌ Could not extract text from the file. Please try a different file.")
            return
        
        # Create tabs for different analysis views
        tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Overview", "🎯 Skills Analysis", "📈 ATS Score", "📝 Raw Text", "💡 Suggestions"])
        
        with tab1:
            st.header("📊 Resume Overview")
            
            # Basic metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Word Count", len(resume_text.split()))
            with col2:
                st.metric("Character Count", len(resume_text))
            with col3:
                st.metric("Lines", len(resume_text.split('\n')))
            with col4:
                st.metric("File Size", f"{file_size:.1f} KB")
            
            # Contact information
            st.subheader("�� Contact Information")
            emails, phones, linkedin = extract_contact_info(resume_text)
            
            col1, col2, col3 = st.columns(3)
            with col1:
                if emails:
                    st.success(f"📧 Email: {emails[0]}")
                else:
                    st.warning("📧 No email found")
            
            with col2:
                if phones:
                    st.success(f"📞 Phone: {phones[0]}")
                else:
                    st.warning("📞 No phone found")
            
            with col3:
                if linkedin:
                    st.success(f"💼 LinkedIn: Found")
                else:
                    st.warning("💼 No LinkedIn found")
            
            # Education
            st.subheader("�� Education")
            education = extract_education(resume_text)
            if education:
                for edu in education[:3]:  # Show first 3
                    st.markdown(f'<span class="success-tag">{edu}</span>', unsafe_allow_html=True)
            else:
                st.warning("No education information detected")
            
            # Experience
            st.subheader("💼 Experience")
            years_exp = extract_experience(resume_text)
            if years_exp > 0:
                st.success(f"Detected {years_exp} years of experience")
            else:
                st.info("No specific years of experience detected")
        
        with tab2:
            st.header("🎯 Skills Analysis")
            
            skills_found = extract_skills(resume_text)
            
            if skills_found:
                for category, skills in skills_found.items():
                    st.subheader(f"🔧 {category}")
                    for skill in skills:
                        st.markdown(f'<span class="skill-tag">{skill}</span>', unsafe_allow_html=True)
                    st.write("")  # Add spacing
            else:
                st.warning("No skills detected. Try adding a skills section to your resume.")
            
            # Skills summary
            total_skills = sum(len(skills) for skills in skills_found.values())
            st.metric("Total Skills Found", total_skills)
        
        with tab3:
            st.header("�� ATS Compatibility Score")
            
            ats_score = calculate_ats_score(resume_text, job_keywords)
            
            # Score visualization
            col1, col2 = st.columns([1, 2])
            
            with col1:
                st.metric("ATS Score", f"{ats_score}/100")
                
                # Color-coded score
                if ats_score >= 80:
                    st.success("🎉 Excellent ATS compatibility!")
                elif ats_score >= 60:
                    st.info("👍 Good ATS compatibility")
                else:
                    st.warning("⚠️ Needs improvement for ATS")
            
            with col2:
                # Progress bar
                progress_color = "green" if ats_score >= 80 else "orange" if ats_score >= 60 else "red"
                st.progress(ats_score / 100)
            
            # Job-specific analysis
            if job_keywords:
                st.subheader("�� Job-Specific Analysis")
                matched_keywords = [kw for kw in job_keywords if re.search(kw, resume_text, re.IGNORECASE)]
                missing_keywords = [kw for kw in job_keywords if kw not in matched_keywords]
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.success(f"✅ Matched: {len(matched_keywords)}/{len(job_keywords)} keywords")
                    for kw in matched_keywords:
                        st.markdown(f'<span class="success-tag">{kw}</span>', unsafe_allow_html=True)
                
                with col2:
                    if missing_keywords:
                        st.warning(f"❌ Missing: {len(missing_keywords)} keywords")
                        for kw in missing_keywords:
                            st.markdown(f'<span class="warning-tag">{kw}</span>', unsafe_allow_html=True)
        
        with tab4:
            st.header("📝 Extracted Text")
            if show_raw_text:
                st.text_area("Raw Text", resume_text, height=400)
            else:
                st.info("Enable 'Show extracted text' in the sidebar to view the raw text")
        
        with tab5:
            st.header("💡 Improvement Suggestions")
            
            suggestions = generate_improvement_suggestions(resume_text, skills_found, ats_score)
            
            if suggestions:
                for i, suggestion in enumerate(suggestions, 1):
                    st.markdown(f"{i}. {suggestion}")
            else:
                st.success("🎉 Your resume looks great! No major improvements needed.")
            
            # Additional tips
            st.subheader("�� General Resume Tips")
            tips = [
                "Use action verbs to describe your achievements",
                "Quantify your accomplishments with numbers and percentages",
                "Keep your resume to 1-2 pages maximum",
                "Use a clean, professional format",
                "Include relevant keywords from job descriptions",
                "Proofread for spelling and grammar errors",
                "Use consistent formatting throughout",
                "Include a professional summary or objective"
            ]
            
            for tip in tips:
                st.markdown(f"• {tip}")
        
        # Download analysis report
        st.markdown("---")
        st.subheader("📄 Download Analysis Report")
        
        # Generate report
        report = f"""
# Resume Analysis Report
Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## File Information
- File Name: {uploaded_file.name}
- File Size: {file_size:.1f} KB
- Word Count: {len(resume_text.split())}
- Character Count: {len(resume_text)}

## ATS Score: {ats_score}/100

## Skills Found: {sum(len(skills) for skills in skills_found.values())}
{chr(10).join([f"- {category}: {', '.join(skills)}" for category, skills in skills_found.items()])}

## Contact Information
- Email: {emails[0] if emails else 'Not found'}
- Phone: {phones[0] if phones else 'Not found'}
- LinkedIn: {'Found' if linkedin else 'Not found'}

## Improvement Suggestions
{chr(10).join([f"- {suggestion}" for suggestion in suggestions])}
"""
        
        # Create download button
        b64 = base64.b64encode(report.encode()).decode()
        href = f'<a href="data:file/txt;base64,{b64}" download="resume_analysis_report.txt">📥 Download Report</a>'
        st.markdown(href, unsafe_allow_html=True)
    
    else:
        # Landing page content
        st.markdown("---")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("### 🎯 What We Analyze")
            st.markdown("""
            • **ATS Compatibility** - Optimize for applicant tracking systems
            • **Skills Detection** - Identify technical and soft skills
            • **Contact Information** - Verify completeness
            • **Format Analysis** - Check structure and readability
            • **Keyword Matching** - Match against job requirements
            """)
        
        with col2:
            st.markdown("### 📊 Features")
            st.markdown("""
            • **Real-time Analysis** - Instant feedback
            • **Comprehensive Reports** - Detailed insights
            • **Improvement Tips** - Actionable suggestions
            • **Multiple Formats** - PDF and DOCX support
            • **Job-Specific Analysis** - Target specific roles
            """)
        
        with col3:
            st.markdown("### 🚀 Benefits")
            st.markdown("""
            • **Higher ATS Scores** - Pass initial screenings
            • **Better Job Matches** - Align with job requirements
            • **Professional Insights** - Expert-level analysis
            • **Time Saving** - Quick and comprehensive review
            • **Career Growth** - Optimize for success
            """)
        
        # Sample resume tips
        st.markdown("---")
        st.subheader("💡 Quick Resume Tips")
        
        tips_col1, tips_col2 = st.columns(2)
        
        with tips_col1:
            st.markdown("""
            **✅ Do:**
            - Use clear section headers
            - Include quantifiable achievements
            - Use action verbs (led, developed, created)
            - Keep formatting consistent
            - Include relevant keywords
            """)
        
        with tips_col2:
            st.markdown("""
            **❌ Don't:**
            - Use fancy fonts or graphics
            - Include personal information (age, photo)
            - Use generic objective statements
            - Make it longer than 2 pages
            - Include irrelevant experience
            """)

if __name__ == "__main__":
    main()