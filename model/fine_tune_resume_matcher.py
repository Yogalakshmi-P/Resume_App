# Install dependencies if needed
# !pip install datasets sentence-transformers torch pdfplumber

from datasets import load_dataset
from sentence_transformers import InputExample, SentenceTransformer, losses
from torch.utils.data import DataLoader

# 1️⃣ Load dataset
ds = load_dataset("anixlynch/resume-skills-matcher")

# 2️⃣ Prepare training examples
train_examples = []
for row in ds['train']:
    jd_text = f"Title: {row['job_title']}\n" \
              f"Required: {row['required_skills']}\n" \
              f"Preferred: {row['preferred_skills']}"
    resume_text = row['skill_category']  # adjust if field name differs
    label = float(row['match_score']) / 100.0  # normalize 0–1
    train_examples.append(InputExample(texts=[jd_text, resume_text], label=label))

# 3️⃣ Load base model
model = SentenceTransformer('all-MiniLM-L6-v2')

# 4️⃣ Create dataloader and loss
train_dataloader = DataLoader(train_examples, shuffle=True, batch_size=16)
train_loss = losses.CosineSimilarityLoss(model)

# 5️⃣ Train model
model.fit(
    train_objectives=[(train_dataloader, train_loss)],
    epochs=3,
    warmup_steps=100
)

# 6️⃣ Save fine-tuned model
model.save("model/fine_tune_resume_matcher")

print("✅ Model fine-tuned and saved at 'model/fine_tune_resume_matcher'")
