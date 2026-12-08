import base64

import streamlit.components.v1 as components


def render_puter_component(prompt: str, model: str):
    prompt_encoded = base64.b64encode(
        prompt.encode("utf-8")
    ).decode("ascii")

    model_encoded = base64.b64encode(
        model.encode("utf-8")
    ).decode("ascii")

    html = f"""
    <!doctype html>
    <html>
      <body>
        <div id="status">Connecting to Puter.js...</div>
        <script src="https://cdn.jsdelivr.net/npm/streamlit-component-lib@2/dist/streamlit-component-lib.js"></script>
        <script src="https://js.puter.com/v2/"></script>
        <script>
          const prompt = new TextDecoder().decode(
            Uint8Array.from(atob("{prompt_encoded}"), character => character.charCodeAt(0))
          );
          const model = new TextDecoder().decode(
            Uint8Array.from(atob("{model_encoded}"), character => character.charCodeAt(0))
          );

          Streamlit.setFrameHeight(80);

          (async () => {{
            try {{
              document.getElementById("status").textContent =
                "Generating assessment with Puter.js...";

              const response = await puter.ai.chat(prompt, {{
                model: model,
                temperature: 0
              }});

              let text = response;
              if (typeof response === "object" && response !== null) {{
                text =
                  response.message?.content ??
                  response.text ??
                  (typeof response.toString === "function"
                    ? response.toString()
                    : JSON.stringify(response));
              }}

              document.getElementById("status").textContent =
                "Assessment completed.";
              Streamlit.setComponentValue({{
                text: String(text),
                error: null
              }});
            }} catch (error) {{
              document.getElementById("status").textContent =
                "Puter.js request failed.";
              Streamlit.setComponentValue({{
                text: null,
                error: error?.message || String(error)
              }});
            }}
          }})();
        </script>
      </body>
    </html>
    """

    return components.html(
        html,
        height=80
    )
