# main.py
# Author: Cameron McGraw

from agent import SupportChatbot
from database import (
    all_classes,
    all_bookings,
    approve_request,
    create_tables,
    reject_request,
    waiting_requests,
)
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import NorthlineFitnessTools


create_tables(DB_FILE)

bot = SupportChatbot(
    "Sunny",
    INSTRUCTIONS,
    NorthlineFitnessTools(DB_FILE),
    OllamaModel(MODEL_NAME)
)

print("Welcome to Northline Fitness Studio!")
print("Type a message, or type quit to stop.")

user_message = input("You: ")

while user_message.lower() != "quit":
    print(f"{bot.name}: {bot.respond(user_message)}")
    user_message = input("You: ")

print(f"Messages in this conversation: {len(bot.history)}")

print("\nStaff Review")

for request in waiting_requests(DB_FILE):
    request_id = request["request_id"]
    booking_id = request["booking_id"]
    new_class_id = request["new_class_id"]

    print(
        f"Request {request_id}: "
        f"Booking {booking_id} to class {new_class_id}"
    )

    answer = input("Approve? yes or no: ").lower()

    if answer == "yes":
        print(approve_request(DB_FILE, request_id))

    elif answer == "no":
        print(reject_request(DB_FILE, request_id))

    else:
        print(f"Request {request_id} is still waiting.")

print("\nNorthline Class Schedule")

for fitness_class in all_classes(DB_FILE):
    print(
        fitness_class["class_id"],
        fitness_class["name"],
        fitness_class["day"],
        fitness_class["time"],
        "Spots left:",
        fitness_class["spots_left"]
    )

print("\nCurrent Bookings")

for booking in all_bookings(DB_FILE):
    print(
        booking["booking_id"],
        booking["member"],
        booking["class_id"],
        booking["status"]
    )