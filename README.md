# Smart Seat Allocation Platform

A lightweight, rule‑based application that automates participant assignment to training sessions, replacing error‑prone manual spreadsheets with enforced constraints and real‑time feedback.

## 🎯 Features

- Prevents session overbooking (max 20 participants per session)
- Ensures each participant is assigned only once
- Respects department‑level quotas per session
- Displays live seat availability and department occupancy

## 🛠️ Tech Stack

- **Backend:** Python (Flask)
- **Frontend:** HTML, CSS, JavaScript
- **Database:** None (in‑memory) – ready for PostgreSQL (Neon) or MongoDB Atlas

## 🚀 Running Locally

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/smart-seat-allocation.git
   cd smart-seat-allocation
