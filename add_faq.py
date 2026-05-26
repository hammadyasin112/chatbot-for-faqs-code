import json
import os

def add_faq():
    """
    Interactive command-line tool to add new questions, answers, and categories 
    to the faqs.json database file.
    """
    faq_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'faqs.json')
    
    # Check if faqs.json exists, otherwise initialize it
    if os.path.exists(faq_file):
        try:
            with open(faq_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except Exception as e:
            print(f"[Error] Failed to read existing faqs.json: {str(e)}")
            data = {"faqs": []}
    else:
        data = {"faqs": []}

    print("====================================================")
    print("      TaskFlow FAQ Database - Add New Entry         ")
    print("====================================================")
    
    # Prompt for details
    category = input("Enter Category (e.g. Account, Billing, Features, General, etc.): ").strip()
    if not category:
        print("[Error] Category cannot be empty. Cancelled.")
        return
        
    question = input("Enter Question: ").strip()
    if not question:
        print("[Error] Question cannot be empty. Cancelled.")
        return
        
    answer = input("Enter Answer: ").strip()
    if not answer:
        print("[Error] Answer cannot be empty. Cancelled.")
        return

    # Calculate next ID
    faqs_list = data.setdefault("faqs", [])
    if faqs_list:
        next_id = max(faq.get("id", 0) for faq in faqs_list) + 1
    else:
        next_id = 1

    # Create new FAQ item
    new_entry = {
        "id": next_id,
        "question": question,
        "answer": answer,
        "category": category
    }

    # Append and save
    faqs_list.append(new_entry)
    
    try:
        with open(faq_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"\n[Success] Added FAQ #{next_id} successfully!")
        print(f"Category: {category}")
        print(f"Question: {question}")
        print("----------------------------------------------------")
    except Exception as e:
        print(f"[Error] Failed to save updated FAQs: {str(e)}")

if __name__ == '__main__':
    while True:
        add_faq()
        choice = input("\nDo you want to add another FAQ? (y/n): ").strip().lower()
        if choice not in ['y', 'yes']:
            print("Exiting FAQ manager. Have a great day!")
            break
        print("\n")
