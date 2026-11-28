# main.py
# Author: Musfique Hossain Fahim

from agent import SupportChatbot
from database import (
    all_appointments,
    approve_request,
    create_tables,
    reject_request,
    waiting_requests,
)
from keyword_model import KeywordModel
from settings import DB_FILE, INSTRUCTIONS
from tools import SunshineTools


def main():
    create_tables(DB_FILE)

    bot = SupportChatbot(
        "Sunny",
        INSTRUCTIONS,
        SunshineTools(DB_FILE),
        KeywordModel(),
    )

    print("Welcome to Sunshine Auto Sales!")
    print("Type a message, or type quit to stop.")

    user_message = input("You: ")

    while user_message.lower().strip() != "quit":
        print(f"{bot.name}: {bot.respond(user_message)}")
        user_message = input("You: ")

    print(f"Messages in this conversation: {len(bot.history)}")

    print("\nStaff review")

    for request in waiting_requests(DB_FILE):
        number = request["number"]
        appointment_id = request["appointment_id"]
        new_date = request["new_date"]

        print(f"Request {number}: {appointment_id} to {new_date}")

        answer = input("Approve? yes or no: ").lower().strip()

        if answer == "yes":
            print(approve_request(DB_FILE, number))
        elif answer == "no":
            print(reject_request(DB_FILE, number))
        else:
            print(f"Request {number} is still waiting.")

    print("\nCurrent appointments:")

    for appointment in all_appointments(DB_FILE):
        print(
            appointment["appointment_id"],
            appointment["appointment_date"],
            appointment["status"],
        )


if __name__ == "__main__":
    main()
