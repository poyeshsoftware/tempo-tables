FROM python:3.12-alpine
WORKDIR /app
COPY tempo.py LICENSE ./
COPY site/*.bin ./site/
USER 65534:65534
ENTRYPOINT ["python","-B","tempo.py"]
CMD ["--help"]
