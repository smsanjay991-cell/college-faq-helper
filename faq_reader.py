from pathlib import Path
def read_faq(path):
    sections = []

    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            sections.append({"title": line[3:], "text": ""})
        elif sections and line.strip():
            old = sections[-1]["text"]
            sections[-1]["text"] = (old + " " + line).strip()

    return sections

sections = read_faq("data/faq.md")

for number, section in enumerate(sections, start=1):
    print(number, section["title"])

while True:
    choice = input("\nEnter FAQ number or bye: ")
    if choice.lower() == "bye":
        print("Goodbye!")
        break

    if choice.isdigit():
        number = int(choice)

        if 1 <= number <= len(sections):
            print(sections[number - 1]["title"])
            print(sections[number - 1]["text"])
        else:
            print("Invalid number")
    else:
        print("Please enter a valid number")