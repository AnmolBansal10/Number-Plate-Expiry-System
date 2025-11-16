import re
from datetime import datetime, timedelta

# Constants for vehicle lifetime
VEHICLE_LIFETIME_YEARS = 15
VEHICLE_LIFETIME_EXTENDED_YEARS = 20

def validate_plate_format(text):
    """
    Validates if the extracted text matches a common Indian number plate format.
    Applies cleaning to the text before validation.
    
    :param text: Raw text from OCR
    :return: (bool, str) - (is_valid, cleaned_plate_text)
    """
    if not text:
        return False, None
        
    # 1. Cleaning: Remove spaces and convert to uppercase
    cleaned_text = re.sub(r'[\s\-\.]', '', text).upper()
    
    # 2. Regex: Matches formats like MH12AB1234, DL1CC1234, RJ14UA8899
    # Format: 2 letters (State) -> 1-2 digits (RTO) -> 1-3 letters (Series) -> 1-4 digits (Number)
    # This regex is a general approximation.
    pattern = re.compile(r"^[A-Z]{2}[0-9]{1,2}[A-Z]{1,3}[0-9]{1,4}$")
    
    if pattern.match(cleaned_text):
        return True, cleaned_text
    
    # Handle potential OCR errors (e.g., 'O' as '0', 'I' as '1')
    # This is a common pain point.
    # Let's try replacing common mix-ups.
    
    # 1. 'O' -> '0', 'I' -> '1', 'Z' -> '2', 'S' -> '5', 'G' -> '6', 'B' -> '8'
    # We only do this for the *numeric* parts.
    
    # A simplified correction (more advanced logic could be context-aware)
    # If initial regex fails, let's try a common swap
    text_corrected = cleaned_text.replace('O', '0').replace('I', '1').replace('Z', '2').replace('S', '5')
    
    if pattern.match(text_corrected):
        return True, text_corrected

    return False, cleaned_text  # Return original cleaned text if invalid

def check_registration_expiry(registration_date_str):
    """
    Checks if a vehicle's registration is expired based on its registration date.
    
    :param registration_date_str: Date string in 'YYYY-MM-DD' format
    :return: (str, str) - (expiry_status, time_left_message)
    """
    try:
        reg_date = datetime.strptime(registration_date_str, '%Y-%m-%d')
        today = datetime.now()
        
        # Calculate full expiry dates
        expiry_date = reg_date + timedelta(days=VEHICLE_LIFETIME_YEARS * 365.25)
        hard_expiry_date = reg_date + timedelta(days=VEHICLE_LIFETIME_EXTENDED_YEARS * 365.25)

        # Check status
        if today > hard_expiry_date:
            days_over = (today - hard_expiry_date).days
            return "Hard Expired", f"Expired {days_over // 365} years ago (Max 20yr limit reached)."
        
        elif today > expiry_date:
            days_over = (today - expiry_date).days
            return "Expired (Pending Extension)", f"Expired {days_over} days ago. Eligible for 5-year extension."
        
        elif (expiry_date - today).days <= 365:
            days_left = (expiry_date - today).days
            return "Expires Soon", f"Valid. Expires in {days_left} days."
        
        else:
            years_left = (expiry_date - today).days / 365.25
            return "Valid", f"Valid for {years_left:.1f} more years."
            
    except ValueError:
        return "Unknown", "Invalid date format in database."

def get_recycling_status(expiry_status):
    """
    Determines if the number plate is eligible for recycling.
    
    :param expiry_status: The status string from check_registration_expiry
    :return: A note for the RTO database
    """
    if "Expired" in expiry_status:
        return "Eligible for Number Plate Recycling (With Minor Modifications)"
    return "Not Eligible for Recycling"