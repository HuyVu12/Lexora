# Lexora embedding service (BAAI/bge-m3, CPU). Added by scripts/lightning/install_on_studio.sh.
LEXORA_DIR=/teamspace/studios/this_studio/lexora
LEXORA_TOKEN_FILE=/teamspace/studios/this_studio/.lexora-embed-token
nohup python "$LEXORA_DIR/scripts/lightning/embed_server.py" --port 8790 --token-file "$LEXORA_TOKEN_FILE" --idle-minutes 60 >> "$HOME/lexora-embed.log" 2>&1 &
