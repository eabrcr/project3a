FROM python:3.12-slim

#set working directory inside the container
WORKDIR /app

#install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

#copy the rest of the project files
COPY . .

#flask config
ENV FLASK_APP=app.py
ENV FLASK_RUN_HOST=0.0.0.0
ENV FLASK_RUN_PORT=5000

#expose the port Flask will run on
EXPOSE 5000

#start the Flask app
CMD ["flask", "run"]
