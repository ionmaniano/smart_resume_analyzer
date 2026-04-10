# ats_scorer.py - FIXED VERSION with realistic scoring
import re
from collections import Counter
import nltk
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.corpus import stopwords
from config import ATS_KEYWORDS
from textblob import TextBlob

class RealisticATSScorer:
    def __init__(self):
        self.action_verbs = set(ATS_KEYWORDS['action_verbs'])
        self.quantifiable_terms = ATS_KEYWORDS['quantifiable_terms']
        
        # Download required NLTK data if not present
        try:
            nltk.data.find('tokenizers/punkt')
            nltk.data.find('corpora/stopwords')
        except LookupError:
            nltk.download('punkt')
            nltk.download('stopwords')
            
        self.stop_words = set(stopwords.words('english'))
    
    def calculate_realistic_ats_score(self, resume_text, job_description):
        """Calculate a realistic ATS score based on actual ATS criteria."""
        if not resume_text or not job_description:
            return 0, ["Please provide both resume and job description"]
        
        # Individual component scores
        scores = {
            'keyword_density': self._score_keyword_density(resume_text, job_description),
            'formatting': self._score_formatting(resume_text),
            'contact_info': self._score_contact_info(resume_text),
            'section_structure': self._score_section_structure(resume_text),
            'quantifiable_achievements': self._score_quantifiable_achievements(resume_text),
            'action_verbs': self._score_action_verbs(resume_text),
            'length_appropriateness': self._score_length(resume_text),
            'readability': self._score_readability(resume_text)
        }
        
        # Weighted final score (realistic weights based on ATS priorities)
        final_score = (
            scores['keyword_density'] * 0.30 +        # Most important for ATS
            scores['section_structure'] * 0.20 +      # Critical for parsing
            scores['formatting'] * 0.15 +             # Important for parsing
            scores['contact_info'] * 0.10 +           # Essential info
            scores['quantifiable_achievements'] * 0.10 + # Shows impact
            scores['action_verbs'] * 0.05 +           # Writing quality
            scores['length_appropriateness'] * 0.05 + # Appropriate length
            scores['readability'] * 0.05              # Overall quality
        )
        
        # Generate specific, actionable suggestions
        suggestions = self._generate_realistic_suggestions(scores, resume_text, job_description)
        
        return min(final_score, 100), suggestions
    
    def _score_keyword_density(self, resume_text, job_description):
        """Score based on relevant keyword matching (most important for ATS)."""
        # Extract meaningful keywords from job description
        job_keywords = self._extract_job_keywords(job_description)
        resume_text_lower = resume_text.lower()
        
        if not job_keywords:
            return 50  # Neutral score if no keywords identified
        
        matched_keywords = 0
        total_keywords = len(job_keywords)
        
        for keyword in job_keywords:
            if keyword.lower() in resume_text_lower:
                matched_keywords += 1
        
        # Calculate base match percentage
        match_percentage = (matched_keywords / total_keywords) * 100
        
        # Realistic scoring: perfect matches are rare
        if match_percentage >= 80:
            return 95  # Excellent
        elif match_percentage >= 60:
            return 85  # Very good
        elif match_percentage >= 40:
            return 70  # Good
        elif match_percentage >= 25:
            return 55  # Fair
        else:
            return 30  # Poor
    
    def _extract_job_keywords(self, job_description):
        """Extract meaningful keywords from job description."""
        # Clean text and tokenize
        words = word_tokenize(job_description.lower())
        words = [word for word in words if word.isalnum() and len(word) > 2]
        words = [word for word in words if word not in self.stop_words]
        
        # Get word frequency
        word_freq = Counter(words)
        
        # Extract phrases (bigrams and trigrams)
        sentences = sent_tokenize(job_description)
        phrases = []
        
        for sentence in sentences:
            # Look for skill-like phrases
            skill_patterns = [
                r'experience with (\w+(?:\s+\w+)?)',
                r'proficiency in (\w+(?:\s+\w+)?)',
                r'knowledge of (\w+(?:\s+\w+)?)',
                r'familiar with (\w+(?:\s+\w+)?)',
                r'(\w+(?:\s+\w+)?) skills?'
            ]
            
            for pattern in skill_patterns:
                matches = re.findall(pattern, sentence, re.IGNORECASE)
                phrases.extend(matches)
        
        # Combine frequent words and extracted phrases
        important_words = [word for word, freq in word_freq.most_common(15) if freq > 1]
        
        return list(set(important_words + phrases))
    
    def _score_formatting(self, resume_text):
        """Score formatting for ATS compatibility."""
        score = 100
        
        # Check for problematic elements
        issues = []
        
        # Headers and tables (ATS unfriendly)
        if '\t' in resume_text:
            score -= 15
            issues.append("Contains tab characters")
        
        # Special characters that may cause issues
        problematic_chars = ['•', '◦', '▪', '▫', '‣', '⁃']
        if any(char in resume_text for char in problematic_chars):
            score -= 10
            issues.append("Contains special bullet characters")
        
        # Check for consistent date formatting
        date_patterns = [
            r'\d{4}\s*[-–—]\s*\d{4}',  # 2020-2023
            r'\d{1,2}/\d{4}\s*[-–—]\s*\d{1,2}/\d{4}',  # 01/2020-12/2023
        ]
        
        date_found = any(re.search(pattern, resume_text) for pattern in date_patterns)
        if not date_found:
            score -= 15
            issues.append("No consistent date formatting found")
        
        # Check for section breaks
        if len(resume_text.split('\n\n')) < 3:
            score -= 10
            issues.append("Insufficient section breaks")
        
        return max(score, 20)
    
    def _score_contact_info(self, resume_text):
        """Score contact information completeness."""
        score = 0
        
        # Email (essential)
        if re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', resume_text):
            score += 40
        
        # Phone number (essential)
        phone_patterns = [
            r'\(\d{3}\)\s*\d{3}[-.\s]?\d{4}',
            r'\d{3}[-.\s]?\d{3}[-.\s]?\d{4}',
            r'\+\d{1,3}\s?\d{3}[-.\s]?\d{3}[-.\s]?\d{4}'
        ]
        if any(re.search(pattern, resume_text) for pattern in phone_patterns):
            score += 40
        
        # LinkedIn (recommended)
        if re.search(r'linkedin\.com/in/[\w-]+', resume_text, re.IGNORECASE):
            score += 10
        
        # Location (city, state)
        if re.search(r'[A-Z][a-z]+,\s*[A-Z]{2}', resume_text):
            score += 10
        
        return score
    
    def _score_section_structure(self, resume_text):
        """Score the presence of standard resume sections."""
        required_sections = {
            'contact': r'(email|phone|linkedin)',
            'summary': r'(summary|objective|profile)',
            'experience': r'(experience|employment|work)',
            'education': r'(education|degree|university)',
            'skills': r'(skills|competencies|technical)'
        }
        
        found_sections = 0
        resume_lower = resume_text.lower()
        
        for section_name, pattern in required_sections.items():
            if re.search(pattern, resume_lower):
                found_sections += 1
        
        # Score based on completeness
        completeness = found_sections / len(required_sections)
        
        if completeness >= 0.8:
            return 95
        elif completeness >= 0.6:
            return 80
        elif completeness >= 0.4:
            return 60
        else:
            return 30
    
    def _score_quantifiable_achievements(self, resume_text):
        """Score based on quantifiable achievements and metrics."""
        quantification_patterns = [
            r'\d+%',  # Percentages
            r'\$[\d,]+',  # Dollar amounts
            r'\d+\+?\s*(million|thousand|k|m)\b',  # Large numbers
            r'(increased|improved|reduced|grew|generated|saved)\s+.*?\d+',  # Action with numbers
            r'\d+\s*(team|people|employees|members)',  # Team sizes
            r'\d+\s*(years?|months?)\s*(of\s+)?experience',  # Experience duration
        ]
        
        total_quantifications = 0
        for pattern in quantification_patterns:
            matches = re.findall(pattern, resume_text, re.IGNORECASE)
            total_quantifications += len(matches)
        
        # Realistic scoring based on quantification density
        if total_quantifications >= 8:
            return 95
        elif total_quantifications >= 5:
            return 80
        elif total_quantifications >= 3:
            return 65
        elif total_quantifications >= 1:
            return 45
        else:
            return 20
    
    def _score_action_verbs(self, resume_text):
        """Score based on strong action verbs usage."""
        resume_words = set(word_tokenize(resume_text.lower()))
        action_verbs_found = resume_words.intersection(self.action_verbs)
        
        verb_count = len(action_verbs_found)
        
        if verb_count >= 10:
            return 95
        elif verb_count >= 7:
            return 80
        elif verb_count >= 4:
            return 65
        elif verb_count >= 2:
            return 50
        else:
            return 25
    
    def _score_length(self, resume_text):
        """Score based on appropriate resume length."""
        word_count = len(resume_text.split())
        
        # Optimal range: 300-700 words
        if 300 <= word_count <= 700:
            return 100
        elif 200 <= word_count < 300:
            return 75  # A bit short
        elif 700 < word_count <= 900:
            return 80  # Acceptable length
        elif word_count > 900:
            return 50  # Too long
        else:
            return 30  # Too short
    
    def _score_readability(self, resume_text):
        """Score overall readability and structure."""
        sentences = sent_tokenize(resume_text)
        
        if not sentences:
            return 0
        
        # Average sentence length (should be moderate)
        avg_sentence_length = sum(len(sent.split()) for sent in sentences) / len(sentences)
        
        # Bullet points usage
        bullet_indicators = ['•', '·', '-', '*']
        has_bullets = any(char in resume_text for char in bullet_indicators)
        
        score = 50  # Base score
        
        # Sentence length scoring
        if 10 <= avg_sentence_length <= 20:
            score += 25  # Good sentence length
        elif avg_sentence_length < 10:
            score += 15  # A bit short but okay
        else:
            score += 5   # Too long
        
        # Bullet points bonus
        if has_bullets:
            score += 25
        
        return min(score, 100)
    
    def _generate_realistic_suggestions(self, scores, resume_text, job_description):
        """Generate specific, actionable suggestions based on scoring."""
        suggestions = []
        
        # Keyword density suggestions
        if scores['keyword_density'] < 60:
            suggestions.append("🎯 Include more keywords from the job description. Focus on technical skills, tools, and job-specific terms mentioned in the posting.")
        
        # Contact information
        if scores['contact_info'] < 80:
            suggestions.append("📞 Ensure your resume includes a professional email address and phone number at the top.")
        
        # Section structure
        if scores['section_structure'] < 70:
            suggestions.append("📋 Use standard section headers: Summary, Experience, Education, and Skills. These help ATS systems categorize your information correctly.")
        
        # Formatting issues
        if scores['formatting'] < 70:
            suggestions.append("📄 Use simple formatting: avoid tables, text boxes, and special characters. Stick to standard fonts and clear section breaks.")
        
        # Quantifiable achievements
        if scores['quantifiable_achievements'] < 60:
            suggestions.append("📊 Add specific numbers and metrics to your achievements (e.g., 'Increased sales by 25%' or 'Managed team of 8 people').")
        
        # Action verbs
        if scores['action_verbs'] < 60:
            suggestions.append("💪 Start your bullet points with strong action verbs like 'implemented,' 'optimized,' 'led,' or 'achieved.'")
        
        # Length
        if scores['length_appropriateness'] < 70:
            word_count = len(resume_text.split())
            if word_count < 300:
                suggestions.append("📝 Your resume might be too brief. Add more details about your experience, achievements, and skills.")
            else:
                suggestions.append("✂️ Consider condensing your resume. Aim for 1-2 pages with the most relevant information.")
        
        # Readability
        if scores['readability'] < 70:
            suggestions.append("📖 Improve readability by using bullet points, consistent formatting, and clear section breaks.")
        
        # Add priority levels to suggestions
        high_priority = []
        medium_priority = []
        low_priority = []
        
        for suggestion in suggestions:
            if any(keyword in suggestion for keyword in ['keywords', 'contact', 'section']):
                high_priority.append(suggestion)
            elif any(keyword in suggestion for keyword in ['numbers', 'metrics', 'achievements']):
                medium_priority.append(suggestion)
            else:
                low_priority.append(suggestion)
        
        # Return prioritized suggestions
        return high_priority + medium_priority + low_priority

def calculate_ats_score(resume_text, job_description, skill_weight=40, 
                       experience_weight=30, education_weight=20, keywords_weight=10):
    """Main function to calculate realistic ATS score."""
    scorer = RealisticATSScorer()
    return scorer.calculate_realistic_ats_score(resume_text, job_description)

def get_ats_suggestions(resume_text, job_description):
    """Get realistic ATS optimization suggestions."""
    scorer = RealisticATSScorer()
    _, suggestions = scorer.calculate_realistic_ats_score(resume_text, job_description)
    return suggestions

def debug_ats_scoring(resume_text, job_description):
    """Debug function to see detailed ATS scoring breakdown."""
    scorer = RealisticATSScorer()
    
    if not resume_text or not job_description:
        print("ERROR: Missing resume text or job description")
        return
    
    print("=== ATS SCORING DEBUG ===")
    print(f"Resume length: {len(resume_text)} characters, {len(resume_text.split())} words")
    print(f"Job description length: {len(job_description)} characters")
    
    # Calculate individual scores
    scores = {
        'keyword_density': scorer._score_keyword_density(resume_text, job_description),
        'formatting': scorer._score_formatting(resume_text),
        'contact_info': scorer._score_contact_info(resume_text),
        'section_structure': scorer._score_section_structure(resume_text),
        'quantifiable_achievements': scorer._score_quantifiable_achievements(resume_text),
        'action_verbs': scorer._score_action_verbs(resume_text),
        'length_appropriateness': scorer._score_length(resume_text),
        'readability': scorer._score_readability(resume_text)
    }
    
    print("\nIndividual Scores:")
    for category, score in scores.items():
        print(f"  {category}: {score:.1f}/100")
    
    # Calculate final weighted score
    final_score = (
        scores['keyword_density'] * 0.30 +
        scores['section_structure'] * 0.20 +
        scores['formatting'] * 0.15 +
        scores['contact_info'] * 0.10 +
        scores['quantifiable_achievements'] * 0.10 +
        scores['action_verbs'] * 0.05 +
        scores['length_appropriateness'] * 0.05 +
        scores['readability'] * 0.05
    )
    
    print(f"\nFinal Weighted Score: {final_score:.1f}/100")
    
    # Show keyword analysis
    job_keywords = scorer._extract_job_keywords(job_description)
    print(f"\nExtracted Job Keywords ({len(job_keywords)}):")
    print(f"  {job_keywords[:10]}...")  # Show first 10
    
    matched_keywords = []
    resume_lower = resume_text.lower()
    for keyword in job_keywords:
        if keyword.lower() in resume_lower:
            matched_keywords.append(keyword)
    
    print(f"\nMatched Keywords ({len(matched_keywords)}):")
    print(f"  {matched_keywords[:10]}...")  # Show first 10
    
    return scores, final_score

class ATSOptimizer:
    """Realistic ATS optimization with specific recommendations."""
    
    def __init__(self):
        self.scorer = RealisticATSScorer()
    
    def get_optimization_report(self, resume_text, job_description):
        """Get comprehensive optimization report with specific improvements."""
        base_score, suggestions = self.scorer.calculate_realistic_ats_score(
            resume_text, job_description
        )
        
        # Analyze specific areas for improvement
        improvement_areas = self._identify_improvement_areas(resume_text, job_description)
        
        # Generate before/after examples
        examples = self._generate_improvement_examples(resume_text, job_description)
        
        return {
            'current_score': base_score,
            'suggestions': suggestions,
            'improvement_areas': improvement_areas,
            'examples': examples,
            'priority_actions': self._get_priority_actions(base_score, suggestions)
        }
    
    def _identify_improvement_areas(self, resume_text, job_description):
        """Identify specific areas that need improvement."""
        areas = {}
        
        # Check for missing keywords
        job_keywords = self.scorer._extract_job_keywords(job_description)
        resume_lower = resume_text.lower()
        
        missing_keywords = [kw for kw in job_keywords if kw.lower() not in resume_lower]
        if missing_keywords:
            areas['missing_keywords'] = missing_keywords[:8]  # Top 8 missing
        
        # Check for weak action verbs
        weak_verbs = ['responsible for', 'duties included', 'worked on', 'helped with']
        weak_found = [verb for verb in weak_verbs if verb in resume_text.lower()]
        if weak_found:
            areas['weak_language'] = weak_found
        
        # Check for missing quantification
        has_numbers = bool(re.search(r'\d+', resume_text))
        has_percentages = bool(re.search(r'\d+%', resume_text))
        if not has_numbers or not has_percentages:
            areas['missing_metrics'] = True
        
        return areas
    
    def _generate_improvement_examples(self, resume_text, job_description):
        """Generate before/after examples for common improvements."""
        examples = []
        
        # Weak vs strong bullet points
        examples.append({
            'type': 'bullet_improvement',
            'before': 'Responsible for managing the team and completing projects',
            'after': 'Led cross-functional team of 8 members to deliver 5 major projects, exceeding deadlines by 15%'
        })
        
        # Adding quantification
        examples.append({
            'type': 'quantification',
            'before': 'Improved system performance',
            'after': 'Optimized database queries, reducing system response time by 40% and improving user satisfaction scores from 3.2 to 4.6/5'
        })
        
        # Keyword integration
        job_keywords = self.scorer._extract_job_keywords(job_description)
        if job_keywords:
            examples.append({
                'type': 'keyword_integration',
                'before': 'Worked with data to create reports',
                'after': f'Utilized {job_keywords[0] if job_keywords else "Python"} and SQL to develop automated reporting dashboards, reducing manual reporting time by 60%'
            })
        
        return examples
    
    def _get_priority_actions(self, score, suggestions):
        """Identify the top 3 priority actions based on score and suggestions."""
        priority_actions = []
        
        if score < 60:
            priority_actions.append("🚨 URGENT: Add more relevant keywords from the job description")
            priority_actions.append("📋 Fix resume structure with standard sections (Experience, Education, Skills)")
            priority_actions.append("📊 Add quantifiable achievements with specific numbers and percentages")
        elif score < 75:
            priority_actions.append("🎯 Include more job-specific keywords and technical terms")
            priority_actions.append("💪 Replace weak phrases with strong action verbs")
            priority_actions.append("📈 Add more metrics and quantifiable results")
        else:
            priority_actions.append("✨ Fine-tune keyword density for better matching")
            priority_actions.append("📝 Optimize formatting for perfect ATS compatibility")
            priority_actions.append("🎨 Polish language and ensure consistent formatting")
        
        return priority_actions[:3]  # Return top 3