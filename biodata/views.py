from django.shortcuts import render, redirect, get_object_or_404
from django.http import FileResponse, HttpResponseRedirect, HttpResponse
from django.urls import reverse
from .forms import CandidateBiodataForm, SerialSearchForm
from .models import CandidateBiodata, ExcelFile
from biodata.views_weasyprint import generate_pdf
from django.conf import settings
from django.core.mail import EmailMessage
import logging

# Configure logging to output INFO level logs to console
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
import pandas as pd
import os
import openpyxl
from openpyxl.drawing.image import Image as OpenpyxlImage
from django.conf import settings
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
import uuid

logger = logging.getLogger(__name__)

def home_page(request):
    if request.method == 'POST':
        form = CandidateBiodataForm(request.POST, request.FILES)
        if form.is_valid():
            instance = form.save()
            pdf_buffer = generate_pdf(instance)
            # You can save or email the PDF as needed here
            # Redirect after POST to avoid resubmission on refresh
            return redirect('confirmation', candidate_id=instance.id)
        else:
            # Form invalid, render home page with form and errors
            # Add a flag to indicate form errors for template use
            return render(request, 'biodata/home.html', {'form': form, 'form_errors': True})
    else:
        form = CandidateBiodataForm()
    return render(request, 'biodata/home.html', {'form': form})

def biodata_form(request):
    # Deprecated: form handled in home_page now
    return redirect('home_page')

def download_biodata_pdf(request, candidate_id):
    instance = get_object_or_404(CandidateBiodata, id=candidate_id)
    try:
        pdf_buffer = generate_pdf(instance)
        pdf_buffer.seek(0)
        return FileResponse(pdf_buffer, as_attachment=True, filename='biodata.pdf')
    except FileNotFoundError:
        # Handle missing image file gracefully
        return HttpResponse("Error: Some image files are missing. Please contact support.", status=404)

def confirmation_page(request, candidate_id):
    candidate = get_object_or_404(CandidateBiodata, id=candidate_id)
    whatsapp_group_link = "https://chat.whatsapp.com/BltytlRjrZm1HWYvhley24"
    email_sent = True
    try:
        pdf_buffer = generate_pdf(candidate)
        pdf_buffer.seek(0)
        email = EmailMessage(
            subject='Your Biodata Submission Confirmation',
            body='Thank you for submitting your biodata. Please find the attached PDF.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[candidate.email],
        )
        email.attach('biodata.pdf', pdf_buffer.read(), 'application/pdf')
        email.send(fail_silently=False)
    except Exception as e:
        logger.error(f"Failed to send confirmation email to {candidate.email}: {e}")
        email_sent = False
        # Add detailed error message to context for debugging
        return render(request, 'biodata/confirmation.html', {
            'candidate': candidate,
            'whatsapp_group_link': whatsapp_group_link,
            'email_sent': email_sent,
            'error_message': str(e),
        })
    return render(request, 'biodata/confirmation.html', {'candidate': candidate, 'whatsapp_group_link': whatsapp_group_link, 'email_sent': email_sent})

def confirmation_redirect(request):
    return HttpResponseRedirect(reverse('home_page'))

def gallery_page(request):
    # Query all gallery images from the database
    images = GalleryImage.objects.all()
    return render(request, 'biodata/gallery.html', {'images': images})

def contact_us_page(request):
    # Render the contact us page
    return render(request, 'biodata/contact_us.html')

def about_us_page(request):
    # Render the about us page
    return render(request, 'biodata/about_us.html')

from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def serial_search(request):
    import pandas as pd
    import uuid
    import os
    import openpyxl
    import pickle
    import hashlib
    from django.conf import settings
    from django.shortcuts import render
    from .serial_search_forms import SerialSearchForm
    from .models import ExcelFile
    import logging
    import re

    logger = logging.getLogger(__name__)
    results = []
    columns_info = None

    # Directory to store cache files
    cache_dir = os.path.join(settings.MEDIA_ROOT, 'excel_cache')
    if not os.path.exists(cache_dir):
        os.makedirs(cache_dir)

    def get_cache_file_paths(file_path):
        # Use hash of file path and last modified time as cache file name base
        try:
            mtime = str(os.path.getmtime(file_path))
        except Exception:
            mtime = '0'
        cache_key = file_path + '_' + mtime
        file_hash = hashlib.md5(cache_key.encode('utf-8')).hexdigest()
        df_cache_path = os.path.join(cache_dir, f"{file_hash}_df.pkl")
        img_cache_path = os.path.join(cache_dir, f"{file_hash}_img.pkl")
        return df_cache_path, img_cache_path

    def load_cache(file_path):
        df_cache_path, img_cache_path = get_cache_file_paths(file_path)
        if os.path.exists(df_cache_path) and os.path.exists(img_cache_path):
            try:
                with open(df_cache_path, 'rb') as f:
                    df = pickle.load(f)
                with open(img_cache_path, 'rb') as f:
                    image_map = pickle.load(f)
                logger.info(f"Loaded cache for {file_path}")
                return df, image_map
            except Exception as e:
                logger.warning(f"Failed to load cache for {file_path}: {e}")
        return None, None

    def save_cache(file_path, df, image_map):
        df_cache_path, img_cache_path = get_cache_file_paths(file_path)
        try:
            with open(df_cache_path, 'wb') as f:
                pickle.dump(df, f)
            with open(img_cache_path, 'wb') as f:
                pickle.dump(image_map, f)
            logger.info(f"Saved cache for {file_path}")
        except Exception as e:
            logger.warning(f"Failed to save cache for {file_path}: {e}")

    def parse_excel_dob(val):
        import pandas as pd
        if pd.isnull(val):
            return pd.NaT
        if isinstance(val, pd.Timestamp):
            return val
        if isinstance(val, float) or isinstance(val, int):
            try:
                return pd.to_datetime('1899-12-30') + pd.to_timedelta(val, 'D')
            except Exception:
                pass
        try:
            return pd.to_datetime(val, format='%d-%m-%Y', errors='coerce')
        except Exception:
            pass
        try:
            val_str = str(val)
            if len(val_str) == 8 and val_str.isdigit():
                return pd.to_datetime(val_str, format='%d%m%Y', errors='coerce')
        except Exception:
            pass
        return pd.NaT

    if request.method == 'POST':
        form = SerialSearchForm(request.POST)
        if form.is_valid():
            if 'dob' in form.cleaned_data:
                dob_input = form.cleaned_data['dob']
            else:
                logger.error("DOB field missing in form.cleaned_data despite form being valid.")
                dob_input = None

            gender = form.cleaned_data.get('gender', 'Male')
            excel_files = ExcelFile.objects.all()
            if gender == 'Female':
                excel_files = excel_files.filter(file__icontains='Girls')
            elif gender == 'Male':
                excel_files = excel_files.filter(file__icontains='Boys')

            for excel_file in excel_files:
                file_path = excel_file.file.path
                print("[DEBUG] Reading Excel file from:", file_path)  # ADDED DEBUG
                try:
                    # Try loading from persistent cache
                    df, image_map = load_cache(file_path)
                    if df is not None and image_map is not None:
                        logger.info(f"Using cached data for {file_path}")
                    else:
                        logger.error(f"Cached data not found for {file_path}. Please re-upload the file to generate cache.")
                        continue

                    columns = list(df.columns)
                    columns_info = columns
                    logger.info(f"Columns in Excel file {file_path}: {columns}")

                    # DEBUG: Print first few rows to check data
                    logger.info(f"First 5 rows of data:\n{df.head()}")

                    # --- FIND DOB COLUMN (case-insensitive) ---
                    dob_column = None
                    for col in columns:
                        if col.strip().lower() == "dob":
                            dob_column = col
                            break
                    if not dob_column and len(columns) > 3:
                        dob_column = columns[3]  # fallback to 4th column

                    if dob_column:
                        logger.info(f"Searching for DOB: {dob_input} in column: {dob_column}")

                        # Log raw DOB column values before parsing
                        logger.info(f"Raw DOB column sample values: {df[dob_column].head(10).tolist()}")

                        # --- PARSE DATES ---
                        # Strip whitespace from DOB strings before parsing
                        def strip_whitespace(val):
                            if isinstance(val, str):
                                return val.strip()
                            return val
                        # AFTER - replace with this
                        is_already_datetime = pd.api.types.is_datetime64_any_dtype(df[dob_column])
                        logger.info(f"DOB column dtype: {df[dob_column].dtype}, is_datetime: {is_already_datetime}")

                        if not is_already_datetime:
                            df[dob_column] = df[dob_column].apply(strip_whitespace)
                            df[dob_column] = df[dob_column].apply(parse_excel_dob)
                        else:
                            logger.info("DOB column is already datetime, skipping re-parse")
                        
                        # Parse input DOB to datetime (handle both string and date object inputs)
                        # AFTER - tries multiple formats
                        dob_dt = None
                        if isinstance(dob_input, str):
                            # Try dd-mm-yyyy first, then other formats
                            for fmt in ('%d-%m-%Y', '%Y-%m-%d', '%d/%m/%Y', '%m/%d/%Y'):
                                try:
                                    dob_dt = pd.to_datetime(dob_input, format=fmt, errors='coerce')
                                    if not pd.isnull(dob_dt):
                                        logger.info(f"Parsed input DOB '{dob_input}' using format '{fmt}'")
                                        break
                                except Exception:
                                    continue
                        elif hasattr(dob_input, 'strftime'):
                            dob_dt = pd.to_datetime(dob_input)

                        if dob_dt is None or pd.isnull(dob_dt):
                            logger.error(f"Input DOB '{dob_input}' could not be parsed. Check format is dd-mm-yyyy.")
                            results.append({'message': f"Invalid date format entered: '{dob_input}'. Please use dd-mm-yyyy format."})
                            continue
                        dob_str = dob_dt.strftime('%d-%m-%Y')
                        logger.info(f"Final dob_str for matching: '{dob_str}'")

                        # Format Excel DOB column for string comparison
                        try:
                            df['dob_str'] = pd.to_datetime(df[dob_column], errors='coerce').dt.strftime('%d-%m-%Y')
                            logger.info(f"Sample dob_str values after formatting: {df['dob_str'].head(5).tolist()}")
                        except Exception as e:
                            logger.error(f"Failed to format DOB column to string: {e}")
                            continue
                    # --- MATCHING ---
                    mask = df['dob_str'] == dob_str
                    logger.info(f"Input dob_str: '{dob_str}'")
                    logger.info(f"Excel dob_str samples: {df['dob_str'].dropna().head(10).tolist()}")
                    logger.info(f"Exact match count: {mask.sum()}")
                    # AFTER
                    matched_rows = df.loc[mask].copy()  # ← add .copy()
                    logger.info(f"✓ Parsed DOB input: '{dob_str}' from type '{type(dob_input).__name__}'")
                    logger.info(f"✓ DOB column '{dob_column}' sample values: {df['dob_str'].head(5).tolist()}")
                    logger.info(f"✓ Unique DOB values in column: {df['dob_str'].nunique()}")
                    logger.info(f"✓ Matching records found: {len(matched_rows)} out of {len(df)} total records")
                    if len(matched_rows) == 0:
                        logger.warning(f"⚠ No records matched DOB '{dob_str}' in file {os.path.basename(file_path)}")

                    # --- BUILD RESULTS ---
                    if not matched_rows.empty:
                        # Vectorized processing for photo columns
                        photo_cols = [col for col in matched_rows.columns if col.strip().lower() == 'photo']
                        try:
                            wb_temp = openpyxl.load_workbook(file_path, data_only=True)
                            sheet_name = wb_temp.worksheets[0].title
                            wb_temp.close()
                            logger.info(f"Sheet name for image lookup: '{sheet_name}'")
                        except Exception as e:
                            logger.error(f"Could not get sheet name: {e}")
                            sheet_name = None

                        for photo_col in photo_cols:
                            photo_indices = matched_rows.index + 2
                            col_idx = matched_rows.columns.get_loc(photo_col) + 1
                            logger.debug(f"[IMAGE DEBUG] Sheet: {sheet_name}, Photo col: {photo_col}, Indices: {photo_indices.tolist()}, Col idx: {col_idx}")
                            logger.debug(f"[IMAGE DEBUG] First 5 image_map keys: {list(image_map.keys())[:5]}")
                            for idx, excel_row in enumerate(photo_indices):
                                lookup_key_3 = (sheet_name, excel_row, col_idx)
                                lookup_key_2 = (excel_row, col_idx)
                                img_url = image_map.get(lookup_key_3) or image_map.get(lookup_key_2)
                                logger.debug(f"[IMAGE DEBUG] Lookup key 3: {lookup_key_3}, Lookup key 2: {lookup_key_2}, Found: {bool(img_url)}, URL: {img_url}")
                                if img_url:
                                    matched_rows.at[matched_rows.index[idx], photo_col] = img_url
                                    logger.info(f"✓ Image found for key {lookup_key_3}: {img_url}")
                                else:
                                    logger.warning(f"✗ No image found. Tried: {lookup_key_3} and {lookup_key_2}")
                                    logger.warning(f"  Available image_map keys: {list(image_map.keys())[:5]}")

                        # Mask numbers in parent names vectorized
                        def mask_number_in_str(s):
                            import logging
                            if not isinstance(s, str):
                                return s
                            # Updated regex to match phone numbers with optional +, spaces, digits, and possible trailing characters
                            def mask_phone_number(num_str):
                                # Remove spaces
                                num_no_space = num_str.replace(' ', '')
                                # Mask last 5 digits
                                if len(num_no_space) > 5:
                                    masked = num_no_space[:-5] + '*****'
                                else:
                                    masked = '*' * len(num_no_space)
                                return masked

                            # More robust regex to allow optional spaces and possible trailing non-digit characters
                            pattern_mother = re.compile(r'(Mother Name :.*?, &\s*)([\+\d\s]+)')
                            pattern_father = re.compile(r'(Father Name :.*?, &\s*)([\+\d\s]+)')

                            # Log before masking
                            logging.info(f"Original string before masking: {s}")

                            s_new = pattern_mother.sub(lambda m: m.group(1) + mask_phone_number(m.group(2)), s)
                            s_new = pattern_father.sub(lambda m: m.group(1) + mask_phone_number(m.group(2)), s_new)

                            # General regex to mask any phone number pattern (7 or more digits) anywhere in the string
                            def general_mask_phone(match):
                                num_str = match.group()
                                return mask_phone_number(num_str)

                            s_new = re.sub(r'\b\d{7,}\b', general_mask_phone, s_new)

                            # Log after masking
                            logging.info(f"String after masking: {s_new}")

                            return s_new

                        for col in matched_rows.columns:
                            matched_rows[col] = matched_rows[col].apply(mask_number_in_str)

                        # Convert matched rows to dicts for results
                        for idx, row in matched_rows.iterrows():
                            row_data = row.drop(labels=[dob_column, 'dob_str'], errors='ignore').to_dict()
                            results.append({
                                'dob': dob_str,
                                'file_name': os.path.basename(file_path),
                                'row_data': row_data,
                            })
                    else:
                        logger.info("No matched rows found after filtering.")
                except Exception as e:
                    logger.error(f"Error reading Excel file {file_path}: {e}")

        else:
            logger.error(f"Form invalid with errors: {form.errors}")
            dob_input = None
        if not results:
            results.append({'message': 'No results found for the given DOB.'})
    else:
        form = SerialSearchForm()
        # Clear results on page refresh (GET request) to avoid showing old search results
        if request.method == 'GET':
            results = []
    return render(request, 'biodata/serial_search.html', {'form': form, 'results': results, 'columns_info': columns_info})
