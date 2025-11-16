import random

QUOTES = [
    "Push yourself, because no one else is going to do it for you.",
    "Great things never come from comfort zones.",
    "Success doesn't just find you. You have to go out and get it.",
    "The harder you work for something, the greater you'll feel when you achieve it.",
    "Dream it. Wish it. Do it.",
    "Don’t stop when you’re tired. Stop when you’re done.",
    "Believe you can and you’re halfway there.",
    "Stay focused and never give up!",
    "Discipline is doing what needs to be done, even if you don't want to do it.",
    "Success is the sum of small efforts repeated day in and day out."
]

def get_random_quote():
    return random.choice(QUOTES)
