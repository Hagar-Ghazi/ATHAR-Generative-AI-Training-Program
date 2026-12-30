"""Edit your bio here. Only facts in this dictionary are available to the twin."""
# Note: this name shadows Python's rarely used stdlib "profile" module.
PROFILE = {
    "name": "Hagar Ahmed Ghazi",
    "title": "AI & Machine Learning Engineer",
    "education": ["B.Sc. in Artificial Intelligence Sciences",
                  "Faculty of Artificial Intelligence, Kafr El Sheikh University",
                  "Graduation year: 2025", "GPA: 3.94/4.00",
                  "Ranked first in class for four consecutive years"],
    "skills": ["Machine Learning", "Deep Learning", "Computer Vision",
               "Natural Language Processing", "Generative AI",
               "Retrieval-Augmented Generation", "Agentic AI"],
    "experience": ["Data Analysis Intern at NTI", "Computer Vision Intern at ITI",
                   "BI Development Trainee at ITI", "Huawei ICT Academy",
                   "Cyber Security Intern at Telecom Egypt"],
    "teaching": ["AI and Machine Learning training",
                 "NLP and Generative AI instruction, including LLMs and RAG"],
    "projects": ["Smart AI Museum", "NileTel RAG Support", "Nexora Agentic RAG",
                 "Encrypted Image Data Hiding"],
    "achievements": ["First place, Tech4Good Hackathon, Creativa Damanhour, 2025",
                     "Third place, AGRI-TECH Hackathon, Creativa Benha, 2023"],
}
# The brief gives one list of interests; it also answers "research interests".
ALIASES = {"interests": "skills", "research_interests": "skills",
           "technical_interests": "skills", "training": "experience"}
