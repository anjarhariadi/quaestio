def chunk_by_sentences(input_text: str, tokenizer: callable):
    """
    Split the input text into sentences using the tokenizer
    :param input_text: The text snippet to split into sentences
    :param tokenizer: The tokenizer to use
    :return: A tuple containing the list of text chunks and their corresponding token spans
    """
    inputs = tokenizer(input_text, return_tensors='pt', return_offsets_mapping=True)
    token_offsets = inputs['offset_mapping'][0]
    token_ids = inputs['input_ids'][0]
    sep_id = tokenizer.convert_tokens_to_ids(tokenizer.sep_token) if tokenizer.sep_token else -1
    
    chunk_positions = []
    for i, (start, end) in enumerate(token_offsets):
        if start == 0 and end == 0:
            continue  # Skip special tokens with no offset
        token_text = input_text[start:end]
        if token_text == '.':
            is_sentence_end = False
            if i + 1 < len(token_offsets):
                next_start = token_offsets[i+1][0]
                next_end = token_offsets[i+1][1]
                if next_end > next_start:  # Next token has content
                    next_text = input_text[next_start:next_end]
                    # New sentence if next token has content after stripping whitespace
                    stripped_next = next_text.lstrip()
                    if stripped_next and stripped_next[0].isupper():
                        is_sentence_end = True
                    # Or if there's a gap between tokens
                    if next_start > end:
                        is_sentence_end = True
                if sep_id != -1 and token_ids[i+1] == sep_id:
                    is_sentence_end = True
            else:
                is_sentence_end = True  # Last token
            if is_sentence_end:
                chunk_positions.append((i, int(end)))
    
    if not chunk_positions:
        return [input_text.strip()], [(0, len(token_offsets) - 1)]
    
    chunks = []
    span_annotations = []
    prev_end_offset = 0
    prev_token_idx = 0
    for token_idx, end_offset in chunk_positions:
        chunk_text = input_text[prev_end_offset:end_offset].strip()
        if chunk_text:
            chunks.append(chunk_text)
            span_annotations.append((prev_token_idx, token_idx))
        prev_end_offset = end_offset
        prev_token_idx = token_idx
    
    # Add remaining text after last period
    if prev_end_offset < len(input_text):
        remaining = input_text[prev_end_offset:].strip()
        if remaining:
            chunks.append(remaining)
            last_token_idx = len(token_offsets) - 1
            span_annotations.append((prev_token_idx, last_token_idx))
    
    return chunks, span_annotations


def chunked_pooling(
    model_output: 'BatchEncoding', span_annotations: list, max_length=None
):
    # Handle different model output formats
    if hasattr(model_output, 'last_hidden_state'):
        token_embeddings = model_output.last_hidden_state
    elif isinstance(model_output, tuple):
        token_embeddings = model_output[0]
    else:
        token_embeddings = model_output[0]
    
    outputs = []
    for embeddings, annotations in zip(token_embeddings, span_annotations):
        if (
            max_length is not None
        ):  # remove annotations which go beyond the max-length of the model
            annotations = [
                (start, min(end, max_length - 1))
                for (start, end) in annotations
                if start < (max_length - 1)
            ]
        pooled_embeddings = [
            embeddings[start:end].sum(dim=0) / (end - start)
            for start, end in annotations
            if (end - start) >= 1
        ]
        pooled_embeddings = [
            embedding.float().detach().cpu().numpy() for embedding in pooled_embeddings
        ]
        outputs.append(pooled_embeddings)

    return outputs