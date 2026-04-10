# skill_matcher.py - FIXED VERSION (clean structure, no indent bugs)

import re
from collections import defaultdict
from config import SKILLS, INDUSTRY_SKILLS, EXPERIENCE_LEVELS
import difflib
from textblob import TextBlob
import nltk
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np


class AccurateSkillMatcher:
    def __init__(self):
        self.skills_db = SKILLS
        self.industry_db = INDUSTRY_SKILLS
        self.skill_variations = self._build_skill_variations()

    def _build_skill_variations(self):
        """Build a comprehensive dictionary of skill variations for accurate matching."""
        variations = {}

        for category, skills in self.skills_db.items():
            for skill in skills:
                skill_lower = skill.lower()
                variations[skill_lower] = skill

                # Add common variations
                if skill == "JavaScript":
                    variations["js"] = skill
                    variations["javascript"] = skill
                    variations["java script"] = skill
                elif skill == "C++":
                    variations["cpp"] = skill
                    variations["c plus plus"] = skill
                    variations["cplusplus"] = skill
                elif skill == "C#":
                    variations["csharp"] = skill
                    variations["c sharp"] = skill
                elif skill == "Node.js":
                    variations["nodejs"] = skill
                    variations["node js"] = skill
                    variations["node"] = skill
                elif skill == "React":
                    variations["reactjs"] = skill
                    variations["react.js"] = skill
                elif skill == "Vue.js":
                    variations["vuejs"] = skill
                    variations["vue js"] = skill
                    variations["vue"] = skill
                elif skill == "Angular":
                    variations["angularjs"] = skill
                    variations["angular.js"] = skill
                elif skill == "Machine Learning":
                    variations["ml"] = skill
                    variations["machinelearning"] = skill
                elif skill == "Artificial Intelligence":
                    variations["ai"] = skill
                elif skill == "Deep Learning":
                    variations["dl"] = skill
                    variations["deeplearning"] = skill
                elif skill == "MongoDB":
                    variations["mongo"] = skill
                elif skill == "PostgreSQL":
                    variations["postgres"] = skill
                    variations["postgresql"] = skill
                elif skill == "MySQL":
                    variations["my sql"] = skill

                # Add variations without dots, hyphens, and spaces
                variations[skill_lower.replace('.', '')] = skill
                variations[skill_lower.replace('-', ' ')] = skill
                variations[skill_lower.replace(' ', '')] = skill

        return variations

    def extract_skills_from_text(self, text):
        """Extract skills from text with high accuracy using multiple methods."""
        if not text:
            return {}

        found_skills = defaultdict(list)
        text_clean = self._clean_text_for_matching(text)

        # Method 1: Direct exact matching with word boundaries
        for skill_variant, original_skill in self.skill_variations.items():
            if self._is_skill_in_text(skill_variant, text_clean):
                category = self._get_skill_category(original_skill)
                if category:
                    confidence = self._calculate_match_confidence(skill_variant, text_clean)
                    found_skills[category].append({
                        'name': original_skill,
                        'confidence': confidence,
                        'matched_as': skill_variant
                    })

        # Remove duplicates and sort by confidence
        for category in found_skills:
            seen = set()
            unique_skills = []
            for skill in sorted(found_skills[category], key=lambda x: x['confidence'], reverse=True):
                if skill['name'] not in seen:
                    unique_skills.append(skill)
                    seen.add(skill['name'])
            found_skills[category] = unique_skills

        return dict(found_skills)

    def _clean_text_for_matching(self, text):
        """Clean text specifically for skill matching."""
        text = text.lower()
        text = re.sub(r'[,;|•·▪▫‣⁃\n\t]', ' ', text)
        text = re.sub(r'\s+', ' ', text.strip())
        return text

    def _is_skill_in_text(self, skill, text):
        """Check if skill exists in text with proper word boundaries."""
        escaped_skill = re.escape(skill)

        if skill in ['c++', 'c#', '.net', 'asp.net']:
            pattern = escaped_skill
        else:
            pattern = r'\b' + escaped_skill + r'\b'

        return bool(re.search(pattern, text, re.IGNORECASE))

    def _get_skill_category(self, skill):
        """Find which category a skill belongs to."""
        for category, skills in self.skills_db.items():
            if skill in skills:
                return category
        return None

    def _calculate_match_confidence(self, matched_variant, full_text):
        """Calculate confidence score for a skill match."""
        base_confidence = 0.8

        if matched_variant in full_text:
            base_confidence = 0.95

        context_patterns = [
            f"experience with {matched_variant}",
            f"proficient in {matched_variant}",
            f"skilled in {matched_variant}",
            f"expert in {matched_variant}",
            f"knowledge of {matched_variant}",
            f"{matched_variant} development",
            f"{matched_variant} programming"
        ]

        for pattern in context_patterns:
            if pattern in full_text:
                base_confidence = min(base_confidence + 0.05, 1.0)

        return base_confidence

    def compare_skills_accurately(self, resume_text, job_text):
        """Compare resume and job skills with realistic scoring."""
        if not resume_text or not job_text:
            return set(), set(), 0

        resume_skills = self.extract_skills_from_text(resume_text)
        job_skills = self.extract_skills_from_text(job_text)

        resume_skill_names = {s['name'] for cat in resume_skills.values() for s in cat}
        job_skill_names = {s['name'] for cat in job_skills.values() for s in cat}

        matched_skills = resume_skill_names.intersection(job_skill_names)
        missing_skills = job_skill_names - resume_skill_names

        if not job_skill_names:
            match_score = 0
        else:
            direct_match_score = len(matched_skills) / len(job_skill_names)

            if len(job_skill_names) <= 3:
                match_score = direct_match_score * 100
            elif len(job_skill_names) <= 8:
                match_score = direct_match_score * 100
            else:
                match_score = min((direct_match_score * 1.2) * 100, 100)

            related_bonus = self._calculate_related_skills_bonus(resume_skill_names, job_skill_names)
            match_score = min(match_score + related_bonus, 100)

        return matched_skills, missing_skills, match_score

    def _calculate_related_skills_bonus(self, resume_skills, job_skills):
        """Calculate bonus points for related/similar skills."""
        bonus = 0

        skill_families = {
            'web_frontend': ['HTML', 'CSS', 'JavaScript', 'React', 'Vue.js', 'Angular'],
            'web_backend': ['Node.js', 'Django', 'Flask', 'Express.js', 'Spring Boot'],
            'databases': ['MySQL', 'PostgreSQL', 'MongoDB', 'Redis', 'SQL'],
            'cloud_aws': ['AWS', 'EC2', 'S3', 'Lambda', 'CloudFormation'],
            'python_stack': ['Python', 'Django', 'Flask', 'Pandas', 'NumPy'],
            'data_science': ['Python', 'R', 'Machine Learning', 'Statistics', 'Pandas', 'NumPy'],
            'devops': ['Docker', 'Kubernetes', 'Jenkins', 'AWS', 'Linux'],
        }

        for _, skills in skill_families.items():
            resume_in_family = sum(1 for s in skills if s in resume_skills)
            job_in_family = sum(1 for s in skills if s in job_skills)

            if resume_in_family > 0 and job_in_family > 0:
                bonus += min(resume_in_family, job_in_family) * 2

        return min(bonus, 15)  # Cap bonus at 15%


# ===============================
# OUTSIDE CLASS FUNCTIONS
# ===============================

def analyze_job_trends(job_descriptions: list) -> dict:
    """Analyze job descriptions to extract trending skills/keywords."""
    trends = {}
    for desc in job_descriptions:
        words = desc.lower().split()
        for word in words:
            if word.isalpha():
                trends[word] = trends.get(word, 0) + 1
    return dict(sorted(trends.items(), key=lambda x: x[1], reverse=True))


def compare_resume_to_job(resume_text, job_text, industry=None, experience_level=None):
    matcher = AccurateSkillMatcher()
    return matcher.compare_skills_accurately(resume_text, job_text)


def get_skill_recommendations(missing_skills, industry=None):
    """Generate realistic skill recommendations."""
    if not missing_skills:
        return {
            'priority_skills': [],
            'learning_resources': {},
            'time_investment': {},
            'career_impact': {}
        }

    recommendations = {
        'priority_skills': [],
        'learning_resources': {},
        'time_investment': {},
        'career_impact': {}
    }

    # Prioritize skills based on demand and learning curve
    skill_priority_map = {
        'Python': {'priority': 'high', 'time': '6-8 weeks', 'impact': 'Very High'},
        'JavaScript': {'priority': 'high', 'time': '4-6 weeks', 'impact': 'Very High'},
        'SQL': {'priority': 'high', 'time': '3-4 weeks', 'impact': 'High'},
        'Git': {'priority': 'high', 'time': '1-2 weeks', 'impact': 'High'},
        'HTML': {'priority': 'medium', 'time': '2-3 weeks', 'impact': 'Medium'},
        'CSS': {'priority': 'medium', 'time': '2-3 weeks', 'impact': 'Medium'},
        'React': {'priority': 'high', 'time': '4-5 weeks', 'impact': 'Very High'},
        'AWS': {'priority': 'high', 'time': '6-10 weeks', 'impact': 'Very High'},
        'Docker': {'priority': 'medium', 'time': '3-4 weeks', 'impact': 'High'},
        'Node.js': {'priority': 'medium', 'time': '3-4 weeks', 'impact': 'High'},
        'Machine Learning': {'priority': 'medium', 'time': '8-12 weeks', 'impact': 'Very High'},
        'Kubernetes': {'priority': 'medium', 'time': '4-6 weeks', 'impact': 'High'},
        'TensorFlow': {'priority': 'low', 'time': '6-10 weeks', 'impact': 'High'},
    }

    missing_list = list(missing_skills)
    prioritized_skills = []

    for skill in missing_list:
        skill_info = skill_priority_map.get(skill, {
            'priority': 'medium',
            'time': '4-6 weeks',
            'impact': 'Medium'
        })

        prioritized_skills.append({
            'skill': skill,
            'priority': skill_info['priority'],
            'time': skill_info['time'],
            'impact': skill_info['impact']
        })

    priority_order = {'high': 3, 'medium': 2, 'low': 1}
    prioritized_skills.sort(key=lambda x: priority_order[x['priority']], reverse=True)

    recommendations['priority_skills'] = prioritized_skills[:8]

    learning_resources = {
        'Python': [
            'Python.org official tutorial',
            'Automate the Boring Stuff with Python',
            'Python Crash Course book',
            'Codecademy Python course'
        ],
        'JavaScript': [
            'freeCodeCamp JavaScript curriculum',
            'Mozilla Developer Network (MDN) guide',
            'JavaScript.info tutorial',
            'The Modern JavaScript Tutorial'
        ],
        'SQL': [
            'SQLBolt interactive tutorial',
            'W3Schools SQL tutorial',
            'Mode Analytics SQL tutorial',
            'HackerRank SQL practice'
        ],
        'React': [
            'Official React documentation',
            'freeCodeCamp React course',
            'React Developer Tools',
            'Create React App hands-on practice'
        ],
        'AWS': [
            'AWS Free Tier hands-on practice',
            'AWS Training and Certification',
            'A Cloud Guru AWS courses',
            'AWS Well-Architected Framework'
        ]
    }

    for skill_info in recommendations['priority_skills']:
        skill = skill_info['skill']
        if skill in learning_resources:
            recommendations['learning_resources'][skill] = learning_resources[skill]

        recommendations['time_investment'][skill] = skill_info['time']
        recommendations['career_impact'][skill] = skill_info['impact']

    return recommendations


def debug_skill_extraction(text, expected_skills=None):
    """Debug function to see what skills are being extracted."""
    matcher = AccurateSkillMatcher()
    found_skills = matcher.extract_skills_from_text(text)

    print("=== SKILL EXTRACTION DEBUG ===")
    print(f"Text length: {len(text)} characters")
    print(f"First 200 chars: {text[:200]}...")
    print("\nFound skills:")

    total_found = 0
    for category, skills in found_skills.items():
        print(f"\n{category.upper()}:")
        for skill in skills:
            print(f"  - {skill['name']} (confidence: {skill['confidence']:.2f}, matched as: '{skill['matched_as']}')")
            total_found += 1

    print(f"\nTotal skills found: {total_found}")

    if expected_skills:
        print(f"\nExpected skills: {expected_skills}")
        found_names = {s['name'] for cat in found_skills.values() for s in cat}
        missed = set(expected_skills) - found_names
        if missed:
            print(f"Missed skills: {missed}")
        else:
            print("All expected skills found!")

    return found_skills
