"""Interactive command-line client for the local Umi API."""

import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


API_URL = "http://127.0.0.1:8000/ask"
HISTORY_LIMIT = 24


def ask_api(question: str, history: list[dict[str, str]]) -> str | None:
    payload = json.dumps({
        "question": question,
        "history": history,
    }).encode("utf-8")
    request = Request(
        API_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urlopen(request, timeout=180) as response:
            result = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        print(f"\nErreur API HTTP {exc.code}: {detail}")
        return None
    except URLError as exc:
        print(f"\nImpossible de joindre l'API : {exc.reason}")
        return None
    except TimeoutError:
        print("\nL'API n'a pas répondu dans le délai prévu.")
        return None

    answer = result.get("answer")
    if not isinstance(answer, str):
        raise ValueError("La réponse de l'API ne contient pas de champ 'answer'.")
    return answer


def main() -> None:
    history: list[dict[str, str]] = []
    print("Umi - Chat en ligne de commande. Tapez /quit pour quitter.")

    try:
        while True:
            question = input("\nVous : ").strip()
            if not question:
                continue
            if question.lower() in {"/quit", "/exit"}:
                break

            answer = ask_api(question, history)
            if answer is None:
                continue

            print(f"\nUmi : {answer}")
            history.extend([
                {"role": "user", "content": question},
                {"role": "assistant", "content": answer},
            ])
            history = history[-HISTORY_LIMIT:]
    except (EOFError, KeyboardInterrupt):
        pass

    print("\nFin de la conversation.")


if __name__ == "__main__":
    main()
