import warnings
from bs4 import GuessedAtParserWarning

def suppress_wikipedia_warnings():
    """Suppress BeautifulSoup parser warnings from wikipedia module"""
    warnings.filterwarnings("ignore", category=GuessedAtParserWarning)

# Call this function at the start of your main application
suppress_wikipedia_warnings()