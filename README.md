# Gym Admin Portal 🏋️‍♂️

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Open Source Love](https://badges.frapsoft.com/os/v1/open-source.svg?v=103)

A complete **Gym & Fitness Membership Portal** built with **Streamlit** and **MySQL**. This application allows gym administrators to seamlessly manage member registrations, track attendance via QR codes, and maintain a centralized database of gym members.

## 🌟 Features

- **Member Management:** Register new members with their details and membership plan.
- **QR Code Attendance:** Automatically generate QR codes for each user. Scan them to log daily attendance instantly!
- **Database Integration:** Reliable and structured data storage using MySQL (hosted via Aiven in production).
- **Interactive UI:** Built entirely in Python using Streamlit for a fast, responsive, and easy-to-use dashboard.

## 🤝 Open Source & Contributions

**This project is 100% Open Source!** 

I strongly believe in learning in public and sharing code with the community. This repository is distributed under the **MIT License**, meaning you are completely free to use, modify, distribute, and even commercialize the code.

Contributions are what make the open-source community such an amazing place to learn, inspire, and create. **Any contributions you make are greatly appreciated.**

### How to Contribute:
1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 💻 How to Run Locally

If you'd like to run this application on your own machine, follow these steps:

1. **Clone the repository:**
   ```bash
   git clone https://github.com/AshritaPandey/Gym_Admin_Portal.git
   cd Gym_Admin_Portal
   ```

2. **Install dependencies:**
   Make sure you have Python installed. Then run:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up Local Database:**
   - Install MySQL server locally.
   - The app uses `config.py` which falls back to `localhost` with user `root` and password `password`. Ensure your local MySQL credentials match, or update them in `config.py`.
   - The app will automatically attempt to create the `defaultdb` database and necessary tables when it runs!

4. **Run the App:**
   ```bash
   streamlit run app.py
   ```

## 📜 License

Distributed under the MIT License. See the `LICENSE` file for more information.
