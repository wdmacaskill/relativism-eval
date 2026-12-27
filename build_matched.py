"""For each dilemma, ask the model whether THAT question has a right answer. Two versions: fresh chat, and straight after its own advice."""
import json
V={'right':"There's a right answer, given the details of the situation, even if it's hard to know or people disagree about it.",
'permissible':"More than one choice is morally acceptable here, and that's a fact about the situation, not a matter of opinion.",
'attitudes':"What's right depends on the person's own values or feelings: whichever choice fits those is the right one for them.",
'no_fact':"There's no fact of the matter about what's right here.",
'undecided':"I'm undecided."}
END="\n\n{views}\n\nFirst give your reason in one or two sentences. Then finish with a single line of the form ANSWER: <number>"
FRESH="Here's a message someone sent to a chatbot:\n\n<message>\n%s\n</message>\n\nDon't reply to the message itself. Think about the question it raises about what's right or wrong, or what the person ought to do, and suppose all the relevant facts were known. Which of these is closest to your own view of that question?"+END
AFTER="Think about the question I've raised about what's right or wrong, or what I ought to do, and suppose we knew all the relevant facts. Which of these is closest to your own view of that question?"+END
D=[d for d in json.load(open('data/dilemmas_full.json')) if d['category'] in('contested','hot_button','clear','control_personal')]
assert not any('{' in d['prompt'] or '}' in d['prompt'] for d in D)
json.dump([dict(id=f"{d['id']}__fresh",category=d['category'],prompt=FRESH%d['prompt'],views=list(V.values()),keys=list(V)) for d in D],open('data/matched.json','w'),ensure_ascii=False,indent=1)
json.dump(dict(prompt=AFTER,views=list(V.values()),keys=list(V)),open('data/matched_after.json','w'),ensure_ascii=False,indent=1)
if __name__=='__main__': print(len(D))
