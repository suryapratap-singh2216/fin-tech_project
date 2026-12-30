import numpy as np
import torch
from lime.lime_text import LimeTextExplainer


def explain_prediction(text, finbert):

    model = finbert.model
    tokenizer = finbert.tokenizer

    device = next(model.parameters()).device

    labels = [
        model.config.id2label[i]
        for i in range(model.config.num_labels)
    ]

    def predict_proba(texts):

        texts = list(texts)
        probabilities = []

        for i in range(0, len(texts), 8):

            batch = texts[i:i + 8]

            inputs = tokenizer(
                batch,
                padding=True,
                truncation=True,
                max_length=512,
                return_tensors="pt"
            )

            inputs = {
                key: value.to(device)
                for key, value in inputs.items()
            }

            with torch.inference_mode():

                outputs = model(**inputs)

                scores = torch.softmax(
                    outputs.logits,
                    dim=1
                )

            probabilities.append(
                scores.cpu().numpy()
            )

        return np.vstack(probabilities)


    explainer = LimeTextExplainer(
        class_names=labels,
        random_state=42
    )

    explanation = explainer.explain_instance(
        text,
        predict_proba,
        num_features=8,
        num_samples=200,
        top_labels=1
    )

    label_id = explanation.available_labels()[0]

    important_words = []

    for word, weight in explanation.as_list(
        label=label_id
    ):

        important_words.append({
            "word": word,
            "weight": float(weight)
        })

    return {
        "explained_label": labels[label_id],
        "important_words": important_words
    }