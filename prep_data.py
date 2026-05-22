# the code is going to take in the input text and then it will find which documents are most likely to contain it 

# first we need a pdf parser  --> PyMuPdf
# We need a mapper a dictionary which will have the name of the file and and the text inside it as the value 
# A scorer which will compute the document score based on the matches it found in the documents 
# It needs a regex based search, semantics is okay but should carry less weightage --> create a composite scoring 

import fitz
import os 
import glob
from collections import defaultdict
from tqdm.auto import tqdm

# resolve paths against this file's folder so it works from any working directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
all_reports = [x for x in os.listdir(BASE_DIR) if x.endswith(".pdf")]

# now we need a loop which will parse the text from the pdfs and store it as the value in the dict

data_dict = defaultdict(str)  # will not throw a key error if the key is missing

for file in tqdm(all_reports, desc = "processing..."):
    doc = fitz.open(os.path.join(BASE_DIR, file))
    text = ''
    for page_num in range(doc.page_count):
        pt = doc[page_num].get_text()
        text += pt + "\n"

    data_dict[file] = text.lower()