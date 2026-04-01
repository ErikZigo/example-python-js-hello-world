import os
import uuid

from flask import Flask, request
from keboola_query_service import Client

app = Flask(__name__)


def get_query_client():
    base_url = os.environ["QUERY_SERVICE_URL"]
    token = os.environ["KBC_TOKEN"]
    return Client(base_url=base_url, token=token)


def get_branch_id():
    return os.environ["BRANCH_ID"]


def get_workspace_id():
    return os.environ["WORKSPACE_ID"]


@app.route("/", methods=["GET", "POST"])
def index():
    insert_message = ""

    if request.method == "POST":
        try:
            row_id = str(uuid.uuid4())
            player_tag = "TST"
            time_ms = 12345
            client = get_query_client()
            client.execute_query(
                branch_id=get_branch_id(),
                workspace_id=get_workspace_id(),
                statements=[
                    f"INSERT INTO \"KEBOOLA_18\".\"in.c-pexeso\".\"score\" "
                    f"(\"id\", \"player_tag\", \"time_ms\", \"created_at\") "
                    f"VALUES ('{row_id}', '{player_tag}', {time_ms}, CURRENT_TIMESTAMP)"
                ],
                refresh_metadata_on_success=True,
            )
            insert_message = f'<p style="color: green;">Inserted dummy row with id: {row_id}</p>'
        except Exception as e:
            insert_message = f'<p style="color: red;">Insert failed: {e}</p>'

    try:
        client = get_query_client()
        branch_id = get_branch_id()
        workspace_id = get_workspace_id()

        results = client.execute_query(
            branch_id=branch_id,
            workspace_id=workspace_id,
            statements=[
                "SELECT CURRENT_TIMESTAMP AS ts",
                "SHOW TABLES",
            ],
        )

        # Parse CURRENT_TIMESTAMP result
        ts_result = results[0]
        current_ts = ts_result.data[0][0] if ts_result.data else "N/A"

        # Parse SHOW TABLES result
        tables_result = results[1]
        # Find the "name" column index
        col_names = [c.name.lower() for c in tables_result.columns]
        name_idx = col_names.index("name") if "name" in col_names else 1
        table_names = [row[name_idx] for row in tables_result.data]

        tables_html = "".join(f"<li>{name}</li>" for name in table_names)
        if not tables_html:
            tables_html = "<li><em>No tables found in workspace</em></li>"

        return f"""
        <html>
          <body style="font-family: sans-serif; padding: 2rem;">
            <h1>Hello from Keboola!</h1>
            <h2>Snowflake CURRENT_TIMESTAMP</h2>
            <p><code>{current_ts}</code></p>
            <h2>Workspace Tables</h2>
            <ul>{tables_html}</ul>
            <hr>
            <h2>Test Insert</h2>
            {insert_message}
            <form method="POST">
              <button type="submit">Insert dummy row</button>
            </form>
          </body>
        </html>
        """
    except Exception as e:
        return f"""
        <html>
          <body style="font-family: sans-serif; padding: 2rem;">
            <h1>Hello from Keboola!</h1>
            <p style="color: red;">Error connecting to Snowflake: {e}</p>
            <p>Make sure KBC_TOKEN, WORKSPACE_ID, QUERY_SERVICE_URL,
               and BRANCH_ID environment variables are set.</p>
          </body>
        </html>
        """


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
