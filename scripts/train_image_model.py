"""
Image Model Training Script
Trains EfficientNetB0 classifier on adult/normal/violent dataset.

Dataset structure expected:
    data/
      train/
        adult/
        normal/
        violent/
      val/
        adult/
        normal/
        violent/

Usage:
    python scripts/train_image_model.py --data_dir ./data --epochs 15
"""

import argparse
import os

# Guard: only import TF when actually running
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data_dir", default="./data")
    parser.add_argument("--epochs", type=int, default=15)
    parser.add_argument("--batch_size", type=int, default=32)
    parser.add_argument("--output", default="./ai_engine/models/image_model.h5")
    args = parser.parse_args()

    import tensorflow as tf
    from tensorflow.keras.applications import EfficientNetB0
    from tensorflow.keras.applications.efficientnet import preprocess_input
    from tensorflow.keras.models import Model
    from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout
    from tensorflow.keras.preprocessing.image import ImageDataGenerator
    from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint, ReduceLROnPlateau

    IMG_SIZE = (224, 224)
    CLASSES = ["adult", "normal", "violent"]

    # ── Data generators ──────────────────────────────────────────────
    train_gen = ImageDataGenerator(
        preprocessing_function=preprocess_input,
        rotation_range=15,
        horizontal_flip=True,
        zoom_range=0.1,
    )
    val_gen = ImageDataGenerator(preprocessing_function=preprocess_input)

    train_data = train_gen.flow_from_directory(
        os.path.join(args.data_dir, "train"),
        target_size=IMG_SIZE,
        batch_size=args.batch_size,
        classes=CLASSES,
        class_mode="categorical",
    )
    val_data = val_gen.flow_from_directory(
        os.path.join(args.data_dir, "val"),
        target_size=IMG_SIZE,
        batch_size=args.batch_size,
        classes=CLASSES,
        class_mode="categorical",
    )

    # ── Model ────────────────────────────────────────────────────────
    base = EfficientNetB0(weights="imagenet", include_top=False, input_shape=(224, 224, 3))
    base.trainable = False

    x = GlobalAveragePooling2D()(base.output)
    x = Dense(256, activation="relu")(x)
    x = Dropout(0.3)(x)
    out = Dense(len(CLASSES), activation="softmax")(x)
    model = Model(base.input, out)

    model.compile(
        optimizer=tf.keras.optimizers.Adam(1e-3),
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )

    # ── Callbacks ────────────────────────────────────────────────────
    callbacks = [
        EarlyStopping(patience=5, restore_best_weights=True, verbose=1),
        ModelCheckpoint(args.output, save_best_only=True, verbose=1),
        ReduceLROnPlateau(patience=3, factor=0.5, verbose=1),
    ]

    model.fit(
        train_data,
        validation_data=val_data,
        epochs=args.epochs,
        callbacks=callbacks,
    )

    print(f"\n✅ Model saved to {args.output}")


if __name__ == "__main__":
    main()
