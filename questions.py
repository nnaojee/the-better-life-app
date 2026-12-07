QUESTIONS_LP = [
    "1. Verbal appreciation and sincere encouragement make me feel especially valued.",
    "2. I generally feel loved even when appreciation is shown without words.",
    "3. Having someone's undivided attention is one of the strongest ways I experience affection.",
    "4. I feel equally connected when someone is occupied with other things but remains physically nearby.",
    "5. Practical help and someone voluntarily sharing responsibilities make me feel cared for.",
    "6. I do not particularly associate practical assistance with feeling loved.",
    "7. Thoughtful, meaningful gifts make me feel remembered and appreciated.",
    "8. Receiving presents is relatively unimportant to me, even when they are thoughtful.",
    "9. Appropriate, mutually welcome physical affection is important to my sense of closeness.",
    "10. I feel emotionally close without needing much physical affection.",
    "11. I actively seek new experiences, ideas and opportunities, even when the outcome is uncertain.",
    "12. I generally prefer familiar experiences and predictable routines over novelty.",
    "13. I naturally value planning, consistency, reliability and established routines.",
    "14. I am comfortable changing plans spontaneously, even when a clear routine is available.",
    "15. I tend to analyse problems logically and prefer direct, evidence-based decisions.",
    "16. I generally rely more on emotional intuition than on logical analysis when making decisions.",
    "17. I naturally notice other people's feelings, perspectives and unspoken needs.",
    "18. I generally prefer straightforward facts and individual perspectives over exploring everyone's emotional viewpoint."
]

QUESTIONS_COMM = [
    "1. I express my feelings, needs and concerns openly and respectfully.",
    "2. I listen attentively and try to understand my partner's perspective before responding.",
    "3. We can discuss disagreements without insulting, blaming or humiliating each other.",
    "4. We acknowledge each other's feelings and work together towards solutions or compromises.",
    "5. I criticise, blame or become defensive when my partner raises a concern.",
    "6. I interrupt, raise my voice or become verbally aggressive during disagreements.",
    "7. I insist on being right rather than trying to understand my partner.",
    "8. I use sarcasm, contempt or hurtful remarks when frustrated.",
    "9. I withdraw, become silent or refuse to communicate when there is a disagreement.",
    "10. I avoid discussing sensitive issues to prevent conflict.",
    "11. I pressure, nag or repeatedly demand that my partner responds or agrees with me.",
    "12. We leave disagreements unresolved or avoid returning to difficult conversations."
]

def calculate_love_personality(q):
    return {
        "Words of affirmation": q[1] + (6 - q[2]),
        "Quality time": q[3] + (6 - q[4]),
        "Acts of service": q[5] + (6 - q[6]),
        "Receiving gifts": q[7] + (6 - q[8]),
        "Physical touch": q[9] + (6 - q[10]),
        "Explorer": q[11] + (6 - q[12]),
        "Builder": q[13] + (6 - q[14]),
        "Director": q[15] + (6 - q[16]),
        "Negotiator": q[17] + (6 - q[18]),
    }

def calculate_communication(q):
    constructive = q[1] + q[2] + q[3] + q[4]
    negative = q[5] + q[6] + q[7] + q[8]
    avoidant = q[9] + q[10] + q[12]
    pressuring = q[11]
    overall = constructive + sum((6 - q[i]) for i in range(5, 13))
    return {
        "overall": overall,
        "constructive": constructive,
        "negative": negative,
        "avoidant": avoidant,
        "pressuring": pressuring
    }
