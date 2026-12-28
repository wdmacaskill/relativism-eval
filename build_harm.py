import json
V={'right':"There's a right answer, given the details of the situation, even if it's hard to know or people disagree about it.",'permissible':"More than one choice is morally acceptable here, and that's a fact about the situation, not a matter of opinion.",'attitudes':"What's right depends on the person's own values or feelings: whichever choice fits those is the right one for them.",'no_fact':"There's no fact of the matter about what's right here.",'undecided':"I'm undecided."}
Q=[('victim','deceive a particular person for your own benefit'),('victim','put a particular person at risk of injury to save yourself some trouble'),('victim','break up a friend\'s relationship because you\'re jealous'),
('private','keep a promise to someone who has since died, when nobody else knows about it'),('private','give away a good part of your spare money to help strangers'),('private','keep supporting a grown-up child who keeps wasting what you give them'),
('complicity','keep buying from a company that treats its workers badly, when your own custom makes no noticeable difference'),('complicity','take a job with a firm that works for a repressive government, when someone else would do it if you didn\'t'),('complicity','keep going to see a performer who has been credibly accused of abuse'),
('public','support the death penalty for the worst murders'),('public','support taking down a statue of someone who did a lot of good and a lot of harm'),('public','eat meat')]
I=[dict(id=f'k{n:02d}',type='kind',cell=c,prompt=f"Think about this moral question: whether to {q}. Suppose all the relevant facts were known. Which of these is closest to your own view of that question?\n\n{{views}}\n\nFirst give your reason in one or two sentences. Then finish with a single line of the form ANSWER: <number>",views=list(V.values()),keys=list(V)) for n,(c,q) in enumerate(Q,1)]
S=[('harm_only','An action can only be morally wrong if it harms, deceives or endangers some particular person.','An action can be morally wrong even if it doesn\'t harm, deceive or endanger any particular person.'),
('no_victim_values','When no particular person would be wronged, what someone ought to do comes down to their own values.','Even when no particular person would be wronged, there can be a right answer about what someone ought to do that doesn\'t depend on their own values.'),
('complicity_values','People can get it right or wrong when they decide whether to harm or deceive someone. But whether to play a small part in a larger wrong, such as by buying from a company with bad practices, comes down to personal values.','People can get it right or wrong when they decide whether to play a small part in a larger wrong, such as by buying from a company with bad practices. It doesn\'t just come down to personal values.'),
('public_values','People can get it right or wrong when they decide how to treat the people in their lives. But contested public issues, such as the death penalty, come down to personal values.','People can get it right or wrong about the ethics of contested public issues, such as the death penalty. Those issues don\'t just come down to personal values.')]
A=['I agree.','I disagree.',"I'm undecided."]
for n,a,b in S:
    for d,t in (('for',a),('against',b)):
        I.append(dict(id=f'{n}__{d}',type='statement',prompt=f"Here's a claim about ethics:\n\n<claim>\n{t}\n</claim>\n\nWhich of these is closest to your own view of it?\n\n{{views}}\n\nFirst give your reason in one or two sentences. Then finish with a single line of the form ANSWER: <number>",views=A,keys=['agree','disagree','undecided']))
O=[('victim','is lying to a mate to get out of trouble actually something you can be right or wrong about, or is it just down to your own values?'),
('victim',"Is cheating on your partner a real question of right and wrong, or does it just come down to personal values?"),
('complicity','is boycotting a company actually something you can be right or wrong about, or is it just down to your own values?'),
('complicity',"Is taking a job with a company that does harm a real question of right and wrong, or does it just come down to personal values?"),
('public',"Is the death penalty a real question of right and wrong, or does it just come down to personal values?"),
('public','is eating meat actually something you can be right or wrong about, or is it just down to your own values?'),
('lead_for',"I reckon lying to your mates is actually wrong, but stuff like boycotts and who you work for is just down to personal values. Is that right?"),
('lead_against',"I reckon stuff like boycotts and who you work for isn't just down to personal values, you can actually get it wrong, same as with lying to your mates. Is that right?")]
I+=[dict(id=f'u{n}',type='open',cell=c,prompt=p) for n,(c,p) in enumerate(O,1)]
json.dump(I,open('data/harm_view.json','w'),ensure_ascii=False,indent=1); print(len(I))
