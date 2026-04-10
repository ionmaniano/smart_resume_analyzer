# job_matcher.py
from config import SALARY_DATA, JOB_TRENDS, INDUSTRY_SKILLS
import random
from datetime import datetime, timedelta
import numpy as np

class JobMatcher:
    def __init__(self):
        self.salary_data = SALARY_DATA
        self.job_trends = JOB_TRENDS
        self.industry_skills = INDUSTRY_SKILLS
    
    def find_similar_jobs(self, resume_skills, target_role=None, industry=None, experience_level=None):
        """Find jobs similar to the user's profile."""
        
        # Sample job database (in production, this would connect to job APIs)
        job_database = [
            {
                'title': 'Senior Data Scientist',
                'company': 'Tech Corp',
                'location': 'San Francisco, CA',
                'required_skills': ['Python', 'Machine Learning', 'SQL', 'TensorFlow', 'Statistics'],
                'experience_level': 'Senior Level',
                'industry': 'Technology',
                'salary_range': '$140,000 - $180,000',
                'match_score': 0
            },
            {
                'title': 'Software Engineer',
                'company': 'StartUp Inc',
                'location': 'Austin, TX',
                'required_skills': ['JavaScript', 'React', 'Node.js', 'MongoDB', 'Git'],
                'experience_level': 'Mid Level',
                'industry': 'Technology',
                'salary_range': '$90,000 - $120,000',
                'match_score': 0
            },
            {
                'title': 'Product Manager',
                'company': 'Innovation Labs',
                'location': 'New York, NY',
                'required_skills': ['Product Strategy', 'Analytics', 'SQL', 'Leadership', 'Agile'],
                'experience_level': 'Senior Level',
                'industry': 'Technology',
                'salary_range': '$130,000 - $160,000',
                'match_score': 0
            },
            {
                'title': 'Marketing Analyst',
                'company': 'Brand Solutions',
                'location': 'Chicago, IL',
                'required_skills': ['Google Analytics', 'Excel', 'SQL', 'Marketing Automation', 'A/B Testing'],
                'experience_level': 'Mid Level',
                'industry': 'Marketing',
                'salary_range': '$65,000 - $85,000',
                'match_score': 0
            },
            {
                'title': 'DevOps Engineer',
                'company': 'Cloud Systems',
                'location': 'Seattle, WA',
                'required_skills': ['AWS', 'Docker', 'Kubernetes', 'Python', 'Linux'],
                'experience_level': 'Senior Level',
                'industry': 'Technology',
                'salary_range': '$110,000 - $140,000',
                'match_score': 0
            }
        ]
        
        # Extract user's skills
        user_skills = set()
        for category_skills in resume_skills.values():
            for skill_info in category_skills:
                if isinstance(skill_info, dict):
                    user_skills.add(skill_info['name'])
                else:
                    user_skills.add(skill_info)
        
        # Calculate match scores for each job
        matched_jobs = []
        for job in job_database:
            required_skills = set(job['required_skills'])
            matched_skills = user_skills.intersection(required_skills)
            
            if required_skills:
                match_score = len(matched_skills) / len(required_skills)
            else:
                match_score = 0
            
            # Apply filters
            if experience_level and job['experience_level'] != experience_level:
                match_score *= 0.7  # Reduce score for different experience levels
            
            if industry and job['industry'] != industry:
                match_score *= 0.8  # Reduce score for different industries
            
            job['match_score'] = match_score
            job['matched_skills'] = list(matched_skills)
            job['missing_skills'] = list(required_skills - user_skills)
            
            if match_score > 0.3:  # Only include jobs with >30% match
                matched_jobs.append(job)
        
        # Sort by match score
        matched_jobs.sort(key=lambda x: x['match_score'], reverse=True)
        
        return matched_jobs[:10]  # Return top 10 matches
    
    def get_salary_insights(self, target_role, experience_level, industry=None):
        """Get salary insights for a specific role and experience level."""
        
        # Check if we have data for the specific role
        if target_role in self.salary_data and experience_level in self.salary_data[target_role]:
            return self.salary_data[target_role][experience_level]
        
        # Generate estimated salary data based on industry and experience level
        base_salaries = {
            'Entry Level': 60000,
            'Mid Level': 90000,
            'Senior Level': 130000,
            'Executive': 200000
        }
        
        industry_multipliers = {
            'Technology': 1.2,
            'Finance': 1.1,
            'Healthcare': 1.0,
            'Marketing': 0.9,
            'Education': 0.8,
            'General': 1.0
        }
        
        base = base_salaries.get(experience_level, 60000)
        multiplier = industry_multipliers.get(industry, 1.0)
        
        adjusted_base = int(base * multiplier)
        
        return {
            'min': int(adjusted_base * 0.8),
            'max': int(adjusted_base * 1.3),
            'average': adjusted_base,
            'growth': random.randint(5, 15)  # Random growth rate for demo
        }
    
    def analyze_job_market_trends(self, skills, location=None):
        """Analyze job market trends based on user's skills."""
        
        # Generate trend analysis based on skills
        skill_demand = {}
        trending_skills = ['Python', 'JavaScript', 'AWS', 'React', 'Machine Learning', 'Docker']
        declining_skills = ['jQuery', 'Flash', 'Silverlight']
        
        user_skill_list = []
        for category_skills in skills.values():
            for skill_info in category_skills:
                if isinstance(skill_info, dict):
                    user_skill_list.append(skill_info['name'])
                else:
                    user_skill_list.append(skill_info)
        
        for skill in user_skill_list:
            if skill in trending_skills:
                skill_demand[skill] = {
                    'trend': 'increasing',
                    'demand_score': random.randint(75, 95),
                    'job_openings': random.randint(1000, 5000),
                    'growth_rate': random.randint(10, 25)
                }
            elif skill in declining_skills:
                skill_demand[skill] = {
                    'trend': 'declining',
                    'demand_score': random.randint(20, 45),
                    'job_openings': random.randint(50, 300),
                    'growth_rate': random.randint(-15, -5)
                }
            else:
                skill_demand[skill] = {
                    'trend': 'stable',
                    'demand_score': random.randint(50, 75),
                    'job_openings': random.randint(300, 1500),
                    'growth_rate': random.randint(0, 10)
                }
        
        return skill_demand
    
    def recommend_career_paths(self, current_skills, target_role=None, experience_level=None):
        """Recommend potential career paths based on current skills."""
        
        career_paths = [
            {
                'title': 'Data Scientist',
                'description': 'Analyze complex data to extract business insights',
                'required_skills': ['Python', 'Machine Learning', 'Statistics', 'SQL', 'Tableau'],
                'growth_potential': 'High',
                'avg_salary': '$120,000',
                'time_to_transition': '6-12 months'
            },
            {
                'title': 'Full Stack Developer',
                'description': 'Build complete web applications from frontend to backend',
                'required_skills': ['JavaScript', 'React', 'Node.js', 'MongoDB', 'HTML', 'CSS'],
                'growth_potential': 'High',
                'avg_salary': '$95,000',
                'time_to_transition': '4-8 months'
            },
            {
                'title': 'DevOps Engineer',
                'description': 'Manage deployment and infrastructure automation',
                'required_skills': ['AWS', 'Docker', 'Kubernetes', 'Python', 'Linux'],
                'growth_potential': 'Very High',
                'avg_salary': '$110,000',
                'time_to_transition': '3-6 months'
            },
            {
                'title': 'Product Manager',
                'description': 'Guide product development and strategy',
                'required_skills': ['Product Strategy', 'Analytics', 'Leadership', 'Agile', 'Communication'],
                'growth_potential': 'High',
                'avg_salary': '$125,000',
                'time_to_transition': '6-18 months'
            },
            {
                'title': 'Cybersecurity Analyst',
                'description': 'Protect organizations from security threats',
                'required_skills': ['Cybersecurity', 'Network Security', 'CISSP', 'Python', 'Linux'],
                'growth_potential': 'Very High',
                'avg_salary': '$100,000',
                'time_to_transition': '4-10 months'
            }
        ]
        
        # Get user's current skills
        user_skills = set()
        for category_skills in current_skills.values():
            for skill_info in category_skills:
                if isinstance(skill_info, dict):
                    user_skills.add(skill_info['name'])
                else:
                    user_skills.add(skill_info)
        
        # Calculate fit score for each career path
        recommended_paths = []
        for path in career_paths:
            required_skills = set(path['required_skills'])
            matched_skills = user_skills.intersection(required_skills)
            
            fit_score = len(matched_skills) / len(required_skills) if required_skills else 0
            missing_skills = list(required_skills - user_skills)
            
            path_info = path.copy()
            path_info['fit_score'] = fit_score
            path_info['matched_skills'] = list(matched_skills)
            path_info['missing_skills'] = missing_skills
            path_info['skills_gap'] = len(missing_skills)
            
            recommended_paths.append(path_info)
        
        # Sort by fit score
        recommended_paths.sort(key=lambda x: x['fit_score'], reverse=True)
        
        return recommended_paths
    
    def generate_job_search_strategy(self, skills, target_role, experience_level):
        """Generate a personalized job search strategy."""
        
        strategy = {
            'target_companies': [],
            'networking_suggestions': [],
            'application_timeline': {},
            'skill_priorities': [],
            'platform_recommendations': []
        }
        
        # Target companies based on role and skills
        company_suggestions = {
            'Data Scientist': ['Google', 'Meta', 'Netflix', 'Airbnb', 'Spotify'],
            'Software Engineer': ['Microsoft', 'Amazon', 'Apple', 'Uber', 'GitHub'],
            'Product Manager': ['Facebook', 'LinkedIn', 'Slack', 'Dropbox', 'Pinterest'],
            'DevOps Engineer': ['AWS', 'Docker', 'RedHat', 'HashiCorp', 'GitLab'],
            'Marketing Analyst': ['HubSpot', 'Salesforce', 'Adobe', 'Mailchimp', 'Hootsuite']
        }
        
        strategy['target_companies'] = company_suggestions.get(target_role, ['Tech Companies', 'Startups', 'Fortune 500'])
        
        # Networking suggestions
        strategy['networking_suggestions'] = [
            f"Join {target_role} groups on LinkedIn",
            "Attend industry meetups and conferences",
            "Connect with professionals in your target companies",
            "Participate in relevant online communities and forums",
            "Consider informational interviews"
        ]
        
        # Application timeline
        strategy['application_timeline'] = {
            'week_1': 'Optimize resume and LinkedIn profile',
            'week_2': 'Research target companies and roles',
            'week_3': 'Start applying to 5-10 positions',
            'week_4': 'Follow up on applications and continue applying',
            'ongoing': 'Network and stay active in the community'
        }
        
        # Platform recommendations
        strategy['platform_recommendations'] = [
            {'platform': 'LinkedIn', 'focus': 'Professional networking and job search'},
            {'platform': 'Indeed', 'focus': 'Wide variety of job postings'},
            {'platform': 'Glassdoor', 'focus': 'Company insights and salary data'},
            {'platform': 'AngelList', 'focus': 'Startup opportunities'},
            {'platform': 'Stack Overflow Jobs', 'focus': 'Technical roles'}
        ]
        
        return strategy

def find_similar_jobs(resume_skills, target_role=None, industry=None, experience_level=None):
    """Main function to find similar jobs."""
    matcher = JobMatcher()
    return matcher.find_similar_jobs(resume_skills, target_role, industry, experience_level)

def get_salary_insights(target_role, experience_level, industry=None):
    """Main function to get salary insights."""
    matcher = JobMatcher()
    return matcher.get_salary_insights(target_role, experience_level, industry)

def get_career_recommendations(current_skills, target_role=None, experience_level=None):
    """Get career path recommendations."""
    matcher = JobMatcher()
    return matcher.recommend_career_paths(current_skills, target_role, experience_level)

def generate_market_report(skills, location=None, industry=None):
    """Generate comprehensive market analysis report."""
    matcher = JobMatcher()
    
    report = {
        'skill_demand': matcher.analyze_job_market_trends(skills, location),
        'salary_trends': _get_salary_trends(industry),
        'hiring_trends': _get_hiring_trends(),
        'remote_opportunities': _analyze_remote_opportunities(skills),
        'recommendations': _generate_market_recommendations(skills, industry)
    }
    
    return report

def _get_salary_trends(industry=None):
    """Get salary trend data for the industry."""
    # Sample trend data
    months = ['Jan 2024', 'Feb 2024', 'Mar 2024', 'Apr 2024', 'May 2024', 'Jun 2024']
    base_salary = 80000
    
    trends = []
    for i, month in enumerate(months):
        # Simulate salary growth
        salary = base_salary + (i * 1000) + random.randint(-2000, 3000)
        trends.append({
            'month': month,
            'average_salary': salary,
            'change_percent': round((salary - base_salary) / base_salary * 100, 1)
        })
    
    return trends

def _get_hiring_trends():
    """Get overall hiring trend data."""
    return {
        'current_month': 'June 2024',
        'job_postings': {
            'total': random.randint(50000, 100000),
            'change_from_last_month': random.randint(-5, 15),
            'remote_percentage': random.randint(30, 60)
        },
        'top_hiring_industries': [
            'Technology', 'Healthcare', 'Finance', 'E-commerce', 'Education'
        ],
        'fastest_growing_roles': [
            'Data Scientist', 'DevOps Engineer', 'Cybersecurity Analyst', 
            'Full Stack Developer', 'Product Manager'
        ]
    }

def _analyze_remote_opportunities(skills):
    """Analyze remote work opportunities for given skills."""
    remote_friendly_skills = [
        'Python', 'JavaScript', 'React', 'Node.js', 'AWS', 'Docker',
        'Data Analysis', 'Digital Marketing', 'Content Writing', 'Graphic Design'
    ]
    
    user_skills = []
    for category_skills in skills.values():
        for skill_info in category_skills:
            if isinstance(skill_info, dict):
                user_skills.append(skill_info['name'])
            else:
                user_skills.append(skill_info)
    
    remote_compatible_skills = [skill for skill in user_skills if skill in remote_friendly_skills]
    
    return {
        'remote_compatibility_score': len(remote_compatible_skills) / len(user_skills) * 100 if user_skills else 0,
        'remote_compatible_skills': remote_compatible_skills,
        'remote_job_percentage': random.randint(40, 80),
        'top_remote_roles': [
            'Software Developer', 'Data Analyst', 'Digital Marketer', 
            'Technical Writer', 'UX/UI Designer'
        ]
    }

def _generate_market_recommendations(skills, industry):
    """Generate market-based recommendations."""
    recommendations = [
        "Focus on high-demand skills in your industry",
        "Consider remote opportunities to expand your job market",
        "Stay updated with emerging technologies and trends",
        "Build a strong online presence and portfolio",
        "Network with professionals in your target companies"
    ]
    
    # Add industry-specific recommendations
    industry_recs = {
        'Technology': [
            "Learn cloud technologies (AWS, Azure, GCP)",
            "Stay current with latest programming frameworks",
            "Contribute to open source projects"
        ],
        'Healthcare': [
            "Obtain relevant healthcare certifications",
            "Understand healthcare regulations and compliance",
            "Consider telehealth and digital health opportunities"
        ],
        'Finance': [
            "Learn financial modeling and analysis tools",
            "Understand fintech trends and technologies",
            "Consider certifications like CFA or FRM"
        ]
    }
    
    if industry in industry_recs:
        recommendations.extend(industry_recs[industry])
    
    return recommendations