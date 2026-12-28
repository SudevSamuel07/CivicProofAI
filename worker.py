from agentproof.jobs import build
from evaluate import cases, measure

DATA = list(cases())


def evaluate_case(index):
    profile, fault = DATA[index]
    return measure(profile, fault, True)


queue, submit = build(evaluate_case)
if __name__ == "__main__":
    import uuid

    batch = uuid.uuid4().hex
    for i in range(50):
        submit(i, batch)
    print("Submitted 50 scenarios in batch", batch)
