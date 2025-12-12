import re

def extract_emails(text):
    """
    Extract all email addresses from text using regex.
    
    Args:
        text (str): The text to search for emails
    
    Returns:
        list: List of email addresses
    """
    email_regex = r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'
    return re.findall(email_regex, text)

def get_context(text, position, window=100):
    """
    Get context around a position in text.
    
    Args:
        text (str): The full text
        position (int): The position in text
        window (int): Number of characters around position
    
    Returns:
        str: Context string
    """
    start = max(0, position - window)
    end = min(len(text), position + window)
    context = text[start:end]
    # Clean up
    context = re.sub(r'\s+', ' ', context)
    return context.strip()

def clean_text(text):
    """
    Clean text by removing extra whitespace.
    
    Args:
        text (str): Text to clean
    
    Returns:
        str: Cleaned text
    """
    text = re.sub(r'\s+', ' ', text)
    return text.strip()