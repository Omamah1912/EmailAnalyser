# 🍬 Text Candy: AI Email Rewriter

**Text Candy** is an intelligent desktop application that turns rude or informal emails into polished, professional communications.

![Text Candy Theme](https://via.placeholder.com/800x400?text=Text+Candy+Preview) 
*(Note: Upload a screenshot here later!)*

## 🚀 Features

*   **Hybrid Intelligence**: Combining Logistic Regression (AI) with Strict Rule-Based Logic for maximum accuracy.
*   **Tone Selector**: Switch between:
    *   **Formal** ("Kindly attend to...")
    *   **Friendly** ("Let me know when...")
    *   **Concise** (Minimalist structure)
*   **Smart Scoring**: Real-time progress bars showing the probability of Greeting, Closing, and Tone.
*   **Privacy First**: Runs 100% locally on your machine. No cloud uploads.
*   **Strawberry Theme**: A beautiful, modern UI built with CustomTkinter.

## 🛠️ Installation

1.  Clone this repository.
2.  Install dependencies:
    ```bash
    pip install scikit-learn pandas customtkinter pillow
    ```
3.  Run the app:
    ```bash
    python gui_app.py
    ```

## 🧠 How It Works

1.  **Vectorizer**: Converts your text into numbers.
2.  **Analysis**: The AI Model checks for structural elements (Greetings, Closings).
3.  **Rewriting**:
    *   If score is low, it injects the missing parts.
    *   It scans for "informal" words in its dictionary and swaps them for "polite" ones.
    *   It performs a final "Anti-Duplication" check to ensure no repeated phrases.

## 📂 Project Structure

*   `gui_app.py`: The main application (UI).
*   `rewriter_logic.py`: The brain (AI + Logic).
*   `train_model.py`: The script used to train the models.
*   `dataset.json`: The training data.

## 📜 License

This project is open-source. Feel free to fork and sweeten your emails!
