# Indoor Plant Health Care System

Upload a close-up photo of a single leaf. The app identifies the plant, checks whether it is healthy, detects the condition if it is not, and shows care tips.

Built with a fine-tuned MobileNetV2 model (TensorFlow/Keras), a FastAPI backend, and a React frontend.

## Supported plants and conditions

One model, 9 classes. Each class is "plant + condition".

| Plant | Conditions |
|---|---|
| Money plant | Healthy, Bacterial wilt disease, Manganese toxicity |
| Snake plant | Healthy, Anthracnose, Leaf withering |
| Spider plant | Healthy, Fungal leaf spot, Leaf tip necrosis |

## How it works

```
Photo -> resize to 224x224 -> MobileNetV2 (fine-tuned) -> class label
      -> parse plant + condition -> care tips
```

If the top confidence is below 70%, the app answers "Not sure" instead of guessing.

## Project structure

```
plant-app/
  backend/
    main.py               FastAPI app (/predict, /health)
    care_advice.py        Care tips per class
    requirements.txt
    plant_model_v2.keras  Trained model
    class_names.json      Class order saved at training time
  frontend/
    src/App.jsx           Upload page and result view
    src/App.css
  ML/
    split_data.py         Splits raw_data into train/validation/test
    retrain.ipynb         Trains MobileNetV2 and syncs model to backend/
    models/               Saved model + class_names.json backup
```

## Run the backend

```
cd backend
python -m pip install -r requirements.txt
uvicorn main:app --reload
```

- API runs at `http://localhost:8000`
- Test page: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health` should return `"classes": 9`

## Run the frontend

```
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. To point at a different backend, set `VITE_API_URL` in a `.env` file.

## API

`POST /predict` with a multipart form field named `file` (an image).

Supported result:
```json
{
  "supported": true,
  "plant": "Money Plant",
  "condition": "Healthy",
  "is_healthy": true,
  "confidence": 0.93,
  "care": ["Keep it in bright, indirect light.", "..."],
  "alternatives": [{ "label": "Money Plant - Healthy", "confidence": 0.93 }]
}
```

Low-confidence result:
```json
{ "supported": false, "confidence": 0.58, "message": "Not sure about this one. ..." }
```

## Model training

Training is done in a Jupyter notebook (`ML/retrain.ipynb`).

1. **Data:** 787 original leaf photos across 9 classes, split about 70/15/15 into train, validation, and test. Only original photos are used, not pre-augmented copies, so test images never overlap with training images.
2. **Base model:** MobileNetV2 pretrained on ImageNet, with a new head (global average pooling, dropout, 9-way softmax).
3. **Phase 1:** train only the new head with the base frozen (learning rate 1e-3).
4. **Phase 2:** unfreeze the last 30 base layers and fine-tune (learning rate 1e-5) with early stopping.
5. **Augmentation:** flip, rotation, zoom, brightness, and contrast, applied inside the model during training only.
6. **Class weights:** computed automatically from the training folders on every run, so adding photos later needs no code change.

The model includes its own preprocessing, so the backend passes raw 0-255 pixels.

## Results

Test accuracy: **91%** on 128 test images. Weakest classes were snake plant leaf withering (recall 0.79) and snake plant anthracnose (0.85).

## Limitations

- **Small dataset:** about 85 original photos per class, so test scores are noisy (one wrong image moves a class by 8 to 10%).
- **Leaf close-ups only:** the model is trained on single leaves. Whole-plant photos in a pot perform poorly.
- **Variegated healthy leaves:** natural yellow patches on healthy money plant leaves were misread as bacterial wilt in real-world tests. The training data needs more varied healthy photos.
- **Only 3 plants:** any other plant is still forced into one of the 9 classes, sometimes with high confidence. The 70% threshold only catches uncertain cases.
- **Test set is from the same source as training,** so real-world accuracy is likely lower than 91%.
- Care tips are general guidance, not professional horticultural advice.

## Future work

- Add real phone photos, especially variegated healthy leaves and varied backgrounds.
- Keep a separate real-world test folder that is never used for training.
- Add an "unknown plant" class.
- Compare training with and without synthetic (Stable Diffusion) images, tested on real images only.
- Add more plant species.


