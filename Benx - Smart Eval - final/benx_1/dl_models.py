import os
import shutil
import gdown
import zipfile
from benx_1.config import Config
import torch
from scipy.spatial.distance import cosine
from transformers import T5ForConditionalGeneration, T5Tokenizer, BertTokenizer, BertModel

def download_and_extract_model(url, output_dir):
    zip_path = os.path.join(output_dir, 'model.zip')
    gdown.download(url, zip_path, quiet=False)

    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(output_dir)
    os.remove(zip_path)

def predict_t5_tokenizer(input_string):
        model_directory = "./benx_1/dl_models/t5_tokenizer"
        tokenizer = T5Tokenizer.from_pretrained(model_directory, legacy=False)
        model = T5ForConditionalGeneration.from_pretrained(model_directory)
        input_text = f"grammar: {input_string}"
        input_ids = tokenizer.encode(input_text, return_tensors="pt")
        output_ids = model.generate(input_ids, max_length=100)
        output_text = tokenizer.decode(output_ids[0], skip_special_tokens=True)
        return output_text

def predict_bert_similarity(text1, text2, model_name='bert-base-uncased'):
    model = BertModel.from_pretrained(model_name)
    tokenizer = BertTokenizer.from_pretrained(model_name)
    inputs1 = tokenizer(text1, return_tensors='pt', truncation=True, padding=True)
    with torch.no_grad():
        outputs1 = model(**inputs1)
    embedding1 = outputs1.last_hidden_state[:, 0, :].squeeze().detach().numpy()
    inputs2 = tokenizer(text2, return_tensors='pt', truncation=True, padding=True)
    with torch.no_grad():
        outputs2 = model(**inputs2)
    embedding2 = outputs2.last_hidden_state[:, 0, :].squeeze().detach().numpy()
    similarity_score = 1 - cosine(embedding1, embedding2)
    return round(similarity_score, 2)

def evaluate_mark(similarity_score, total_mark):
    thresholds = [0.8, 0.6, 0.4, 0.2]
    marks = [total_mark, total_mark * 0.75, total_mark * 0.5, total_mark * 0.25, 0]  
    for i, threshold in enumerate(thresholds):
        if similarity_score >= threshold:
            return marks[i]
    return 0


model_url = Config.MODEL_URL
output_dir = Config.MODEL_PATH
tokenizer_dir = os.path.join(output_dir, "t5_tokenizer/")

if not os.path.exists(output_dir):
    os.makedirs(output_dir)
    download_and_extract_model(model_url, output_dir)
    
if not os.path.exists(tokenizer_dir):
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    os.makedirs(output_dir)
    download_and_extract_model(model_url, output_dir)
    
if __name__ == "__main__":
    mark = evaluate_mark(predict_bert_similarity(predict_t5_tokenizer("student_answer_text"), "correct_answer"), float(6))
    print(mark)

