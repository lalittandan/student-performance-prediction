# 🎓 Student Performance Prediction

An AI-powered student performance prediction system built using Machine Learning and Streamlit. The project analyzes student performance data to identify students who may be at risk of failing.

## 📌 Project Overview

Student Performance Prediction is a machine learning-based application designed to help teachers identify students who might need additional academic support.

The system uses a calibrated Random Forest model to analyze student data and generate predictions through an interactive dashboard.

## 🚀 Features

- Student performance prediction.
- Identification of students at risk of failing.
- Interactive Streamlit dashboard.
- Performance evaluation using Accuracy, Recall, Precision and AUC.
- Feature importance visualization.
- Data-driven insights to support teachers.

## 🛠️ Technologies Used

- Python
- Machine Learning
- Random Forest
- Streamlit
- Pandas
- Scikit-learn

## 📂 Project Structure

```text
student-performance-prediction/
│
├── .streamlit/
│   └── config.toml
│
├── app.py
├── train.py
├── student-mat.csv
├── model.pkl
├── models.pkl
├── roadmap_pdf.py
├── archive.zip
├── .gitignore
└── README.md
```

## ⚙️ Installation & Setup

1. Clone the repository:

```bash
git clone https://github.com/lalittandan/student-performance-prediction.git
```

2. Navigate to the project directory:

```bash
cd student-performance-prediction
```

3. Install the required dependencies:

```bash
pip install streamlit pandas scikit-learn
```

4. Run the application:

```bash
streamlit run app.py
```

## 📊 Model Evaluation

The application evaluates its predictions using:

- Accuracy
- Recall
- Precision
- ROC-AUC Score

## 🎯 Project Objective

To support teachers in identifying students who may require additional academic attention through machine learning-based predictions.

**Note:** This tool supports teachers and does not replace their professional judgement.

## 👥 Team Information

- Team ID: SRJ-0055
- Event: Srujan Hackathon 2026
- Project ID: AI-03
- Project: Student Performance Prediction

---

⭐ If you find this project interesting, consider giving this repository a star!
