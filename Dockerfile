FROM apache/airflow:2.9.1
COPY requirements.txt /requirements.txt
RUN pip install --no-cache-dir -r /requirements.txt
RUN find /home/airflow/.local -name "libgomp*.so*" -exec ln -sf {} /home/airflow/.local/lib/python3.12/site-packages/libgomp.so.1 \; && \
    echo "/home/airflow/.local/lib/python3.12/site-packages" > /home/airflow/.local/lib/python3.12/site-packages/../../ld.so.conf 2>/dev/null || true
ENV LD_LIBRARY_PATH="/home/airflow/.local/lib/python3.12/site-packages/scikit_learn.libs:/home/airflow/.local/lib/python3.12/site-packages/scipy.libs"