from django.db import models
from django.db import models

class CandidateBiodata(models.Model):
    # Personal Details
    candidate_name = models.CharField(max_length=255)
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
    ]
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, default='Male')
    registration_by = models.CharField(max_length=255, blank=True, null=True)
    registrant_mobile = models.CharField(max_length=20, unique=True)
    candidate_current_city = models.CharField(max_length=255, blank=False, null=False)
    dob = models.CharField(max_length=50, blank=True, null=True)
    MARITAL_STATUS_CHOICES = [
        ('Never Married', 'Never Married'),
        ('One Time Gol-Dhana But then Cancel', 'One Time Gol-Dhana But then Cancel'),
        ('One Time Engagement (Vivah) but afterwards cancel', 'One Time Engagement (Vivah) but afterwards cancel'),
        ('Divorce', 'Divorce'),
        ('Widow', 'Widow'),
    ]
    marital_status = models.CharField(max_length=50, choices=MARITAL_STATUS_CHOICES, default='Never Married')
    DISABILITY_CHOICES = [
        ('No', 'No'),
        ('Yes', 'Yes'),
        ('Minor Problem', 'Minor Problem'),
    ]
    birth_time = models.CharField(max_length=50, blank=True, null=True)
    birth_place = models.CharField(max_length=255)
    RESIDENCE_AREA_CATEGORY_CHOICES = [
        ('Gujarat Region (North , Central , South)', 'Gujarat Region (North , Central , South)'),
        ('Saurshtra - Kachchh Region', 'Saurshtra - Kachchh Region'),
        ('Mumbai - Maharashtra - Rest of India Region', 'Mumbai - Maharashtra - Rest of India Region'),
        ('NRI (Non Residential Indian - Any Visa) Region (Out of India)', 'NRI (Non Residential Indian - Any Visa) Region (Out of India)'),
    ]
    residence_area_category = models.CharField(max_length=100, choices=RESIDENCE_AREA_CATEGORY_CHOICES, blank=True, null=True)
    current_country = models.CharField(max_length=255, blank=True, null=True)
    VISA_STATUS_CHOICES = [
        ('Indian Citizen', 'Indian Citizen'),
        ('NRI - Student Visa', 'NRI - Student Visa'),
        ('NRI - Work Permit', 'NRI - Work Permit'),
        ('NRI - PR', 'NRI - PR'),
        ('NRI - PR In Process', 'NRI - PR In Process'),
        ('NRI - Green Card (USA)', 'NRI - Green Card (USA)'),
        ('NRI - Blue Card (EU)', 'NRI - Blue Card (EU)'),
        ('NRI - Citizenship', 'NRI - Citizenship'),
        ('NRI - Visitor Visa', 'NRI - Visitor Visa'),
        ('NRI - H1B (USA)', 'NRI - H1B (USA)'),
    ]
    visa_status = models.CharField(max_length=30, choices=VISA_STATUS_CHOICES, default='Indian Citizen')
    visa_status_details = models.CharField(max_length=255, blank=True, null=True, editable=False)
    height = models.CharField(max_length=50, blank=True, null=True)
    weight = models.CharField(max_length=50, blank=True, null=True)
    EDUCATION_CHOICES = [
        ('Undergraduate', 'Undergraduate (10th 12th Pass / Fail , Diploma , ITI , Not Completed Graduation)'),
        ('Graduate', 'Graduate (BA , B.Com. , B.Sc. , BE , BTech, LLB , B. Arch., BBA , BCA etc)'),
        ('Masters', 'Masters (MA , MCom., MSc., ME , MTech, M.Arch , M.Phil, etc Masters Degree holders)'),
        ('CA_CS_ICWA_CPA_ACCA_CIMA', 'CA , CS , ICWA , CPA , ACCA , CIMA , etc'),
        ('Doctor', 'Doctor - Medical - Pharmacy - Dentist - Physiotherapist - Paramedical - Nursing'),
        ('PhD_UPSC_GPSC', 'PhD , UPSC , GPSC (IAS , IPS, etc) , Mayor , Civil Services etc'),
        ('Other', 'Any Other Education Category'),
    ]
    education = models.CharField(max_length=255, choices=EDUCATION_CHOICES)
    OCCUPATION_CHOICES = [
        ('Government Job', 'Government Job'),
        ('Private MNC Job', 'Private MNC Job'),
        ('Self Employed (Own Practice)', 'Self Employed (Own Practice)'),
        ('Own Business', 'Own Business'),
        ('Job + Business', 'Job + Business'),
        ('Free Lancing', 'Free Lancing'),
        ('Student (Studies Running)', 'Student (Studies Running)'),
        ('Searching Job', 'Searching Job'),
        ('Home Works (ghar-kaam)', 'Home Works (ghar-kaam)'),
    ]
    occupation = models.CharField(max_length=255, choices=OCCUPATION_CHOICES)
    occupation_details = models.TextField(blank=True, null=True)
    monthly_income = models.CharField(max_length=100, blank=True, null=True)
    SHANI_MANGAL_CHOICES = [
        ('Yes ( Nirdosh )', 'Yes ( Nirdosh )'),
        ('Yes ( Normal)', 'Yes ( Normal)'),
        ('No', 'No'),
        ("Don't Know", "Don't Know"),
        ("Dont't Believe", "Dont't Believe"),
    ]
    shani_mangal = models.CharField(max_length=20, choices=SHANI_MANGAL_CHOICES, blank=True, null=True)

    NADI_CHOICES = [
        ('Aadhya', 'Aadhya'),
        ('Madhya', 'Madhya'),
        ('Antya', 'Antya'),
        ("I Dont Know", "I Dont Know"),
        ("We Dont Believe", "We Dont Believe"),
    ]
    nadi = models.CharField(max_length=20, choices=NADI_CHOICES, blank=True, null=True)

    # Contact Details
    email = models.EmailField(max_length=254, blank=False, null=False)
    whatsapp_number = models.CharField(max_length=20, blank=False, null=False)

    # Family Details
    father_name = models.CharField(max_length=255)
    mother_name = models.CharField(max_length=255)
    father_mobile = models.CharField(max_length=20)
    mother_mobile = models.CharField(max_length=20)
    type_of_brahmin = models.CharField(max_length=255, blank=True, null=True)
    gotra = models.CharField(max_length=255, blank=True, null=True)
    kuldevi = models.CharField(max_length=255, blank=True, null=True)
    siblings = models.CharField(max_length=255, blank=True, null=True)

    # Partner Preferences
    partner_location = models.CharField(max_length=255, blank=True, null=True)
    partner_age_bracket = models.CharField(max_length=100, blank=True, null=True)
    partner_education = models.CharField(max_length=255, blank=True, null=True)
    other_specific_choice = models.TextField(blank=True, null=True)

    # Photograph - use standard ImageField for local storage
    photograph = models.ImageField(upload_to='photographs/')

    submitted_at = models.DateTimeField(auto_now_add=True)

    DECLARATION_CHOICES = [
        ('Agree', 'Agree (ઉપર મુજબ હું માનું છું અને તેમ કરીશ) - મારો બાયોડેટા બુકલેટ માં ચોક્કસ સમાવેશ કરશોજી'),
        ('Disagree', 'Disagree (ઉપર મુજબ હું નહિ માનું)  - મારો બાયોડેટા કેન્સલ કરી દેજો'),
    ]
    declaration = models.CharField(max_length=20, choices=DECLARATION_CHOICES, blank=True, null=True)

    def __str__(self):
        return self.candidate_name

class GalleryImage(models.Model):
    title = models.CharField(max_length=255, blank=True, null=True)
    image = models.ImageField(upload_to='gallery_images/')
    description = models.TextField(blank=True, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title if self.title else f"Image {self.id}"

import os
import uuid
import hashlib
import pickle
import pandas as pd
import openpyxl
from django.conf import settings
from django.db import models

class ExcelFile(models.Model):
    file = models.FileField(upload_to='excel_files/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.file.name

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)  # Save the file first

        # Preprocess and cache the Excel file data and images
        try:
            file_path = self.file.path
            cache_dir = os.path.join(settings.MEDIA_ROOT, 'excel_cache')
            if not os.path.exists(cache_dir):
                os.makedirs(cache_dir)

            # Generate cache file paths based on file hash (must match views.py calculation)
            # Use file_path + mtime for consistency with serial_search cache lookup
            try:
                mtime = str(os.path.getmtime(file_path))
            except Exception:
                mtime = '0'
            cache_key = file_path + '_' + mtime
            file_hash = hashlib.md5(cache_key.encode('utf-8')).hexdigest()
            df_cache_path = os.path.join(cache_dir, f"{file_hash}_df.pkl")
            img_cache_path = os.path.join(cache_dir, f"{file_hash}_img.pkl")

            # Load workbook and extract images from all sheets
            wb = openpyxl.load_workbook(file_path, data_only=True)
            image_map = {}
            import logging
            logger = logging.getLogger(__name__)
            for sheet in wb.worksheets:
                sheet_name = sheet.title
                images = getattr(sheet, '_images', [])
                logger.info(f"Processing sheet '{sheet_name}' with {len(images)} images.")
                for image in images:
                    try:
                        anchor = image.anchor._from
                        img_uuid = str(uuid.uuid4())
                        # Always use the correct extension from the image or default to .png
                        img_ext = os.path.splitext(getattr(image, 'path', ''))[1]
                        if not img_ext:
                            img_ext = '.png'  # fallback if extension missing
                        img_name = f"excel_images/{img_uuid}{img_ext}"
                        img_path = os.path.join(settings.MEDIA_ROOT, img_name)
                        if not os.path.exists(os.path.dirname(img_path)):
                            os.makedirs(os.path.dirname(img_path))
                        with open(img_path, 'wb') as f:
                            f.write(image._data())
                        # Use (sheet_name, row, col) as key for uniqueness across sheets
                        image_map[(sheet_name, anchor.row + 1, anchor.col + 1)] = settings.MEDIA_URL + img_name
                        logger.info(f"Extracted image at ({sheet_name}, row {anchor.row + 1}, col {anchor.col + 1}): {img_name}")
                    except Exception as img_ex:
                        logger.warning(f"Failed to extract image in sheet '{sheet_name}': {img_ex}")

            # Read Excel data into DataFrame
            try:
                df = pd.read_excel(file_path)  # Allow date parsing
            except Exception:
                df = pd.read_excel(file_path, engine='openpyxl')

            # Save DataFrame and image_map to cache files
            with open(df_cache_path, 'wb') as f:
                pickle.dump(df, f)
            with open(img_cache_path, 'wb') as f:
                pickle.dump(image_map, f)

        except Exception as e:
            # Log error but do not prevent saving
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error preprocessing Excel file {self.file.name}: {e}")

