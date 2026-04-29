FROM ollama/ollama
#RUN apt-get update && apt-get install -y wget
#RUN wget https://huggingface.co/xtuner/llava-llama-3-8b-v1_1-gguf/resolve/main/llava-llama-3-8b-v1_1-int4.gguf
#RUN wget https://huggingface.co/xtuner/llava-llama-3-8b-v1_1-gguf/resolve/main/llava-llama-3-8b-v1_1-mmproj-f16.gguf
#RUN wget https://huggingface.co/xtuner/llava-llama-3-8b-v1_1-gguf/resolve/main/OLLAMA_MODELFILE_INT4
#RUN ollama serve & (sleep 5 && ollama create llava-llama3-int4 -f ./OLLAMA_MODELFILE_INT4)
RUN ollama serve & (sleep 5 && ollama pull minicpm-v:8b)
ENTRYPOINT ["bash"]
CMD ["-c", "ollama serve & (sleep 10 && ollama run minicpm-v:8b) && tail -f /dev/null"]
