"""Synthetic fixtures only. Never used to grade development."""
from acceptance import requirements

if __name__ == '__main__':
    print('SIMULATION ONLY | no schematic validation')
    print('Fixed low    GPIO polling    Retained edge    Requirement')
    for group in zip(requirements(False), requirements(True), requirements(True, latched=True)):
        states = ['PASS' if row['passed'] else 'FAIL' for row in group]
        print(f"{states[0]:13}{states[1]:16}{states[2]:17}{group[0]['id']} {group[0]['requirement']}")
