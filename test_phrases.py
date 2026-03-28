"""
Test script to verify phrase detection works
"""

from modules.phrase_matcher import PhraseMatcher


def test_phrase_detection():
    print("🔍 Testing Phrase Detection System...\n")

    matcher = PhraseMatcher()

    # Test cases
    test_phrases = [
        ("hello", "Greeting"),
        ("help me", "Emergency"),
        ("i need water", "Basic Need"),
        ("where is bathroom", "Question"),
        ("thank you", "Response"),
        ("turn left", "Direction"),
        ("good morning", "Greeting"),
        ("call doctor", "Emergency"),
        ("i am tired", "Basic Need"),
        ("what is your name", "Question")
    ]

    context = {
        'emergency_mode': False,
        'greeting_phase': True,
        'awaiting_response': False
    }

    print("Testing exact matches:")
    print("-" * 40)

    for phrase, expected_type in test_phrases:
        result = matcher.match_with_context(phrase, context)
        if result:
            print(f"✓ {phrase:20} -> {result['type']:10} (conf: {result['confidence']:.2f})")
        else:
            print(f"✗ {phrase:20} -> NOT FOUND")

    print("\n" + "=" * 50 + "\n")

    print("Testing partial matches:")
    print("-" * 40)

    partials = ["hel", "wat", "tha", "doct", "bath", "tur"]

    for partial in partials:
        matches = matcher.find_partial_matches(partial)
        print(f"\n'{partial}' suggestions:")
        for match in matches[:3]:  # Show top 3
            print(f"  → {match['text']} ({match['confidence']:.2f})")

    print("\n" + "=" * 50 + "\n")

    print("Testing emergency mode boost:")
    print("-" * 40)

    context['emergency_mode'] = True

    emergency_test = "need help"
    normal_result = matcher.match_with_context(emergency_test, {'emergency_mode': False})
    emergency_result = matcher.match_with_context(emergency_test, context)

    print(f"Normal mode confidence: {normal_result['confidence']:.2f}")
    print(f"Emergency mode confidence: {emergency_result['confidence']:.2f}")
    print(f"Boost factor: {emergency_result['confidence'] / normal_result['confidence']:.2f}x")


if __name__ == "__main__":
    test_phrase_detection()