# Generative AI Assistant - Test Plan

## Test Environment
- Python 3.8+
- Required packages from requirements.txt
- Valid Google API Key

## Test Case Format
Each test case follows this structure:
```
1. Test Case ID: [Unique ID]
2. Test Type: [Functional/Parameter/Edge Case]
3. Description: [Brief description]
4. Preconditions: [Any setup needed]
5. Test Steps:
   - [Step 1]
   - [Step 2]
   - ...
6. Input: 
   - Prompt: [User input]
   - Parameters: [Parameter values]
7. Expected Output:
   - [Expected response characteristics]
8. Pass/Fail Criteria:
   - [Specific conditions to pass]
9. Notes: [Any additional information]
```

## Test Cases

### 1. Chatbot - Classification Mode
**Test Case ID:** TC-001  
**Test Type:** Functional  
**Description:** Verify classification response with default parameters  
**Preconditions:** Application started, valid API key configured  
**Test Steps:**  
1. Launch application
2. Select option 1 (Chatbot)
3. Choose option 1 (Classification)
4. Enter test prompt

**Input:**  
- Prompt: "What is the capital of France?"
- Parameters: Default (temp=0.7, top_p=0.9, top_k=40)

**Expected Output:**
- Response starts with "classification|||"
- Response is 1-3 words
- Example: "classification|||Geography question"

**Pass/Fail Criteria:**
- Response is properly formatted
- Response is received within 10 seconds
- Response is relevant to input

### 2. Chatbot - Explanation Mode
**Test Case ID:** TC-002  
**Test Type:** Functional  
**Description:** Verify detailed explanation response  
**Test Steps:**  
1. Launch application
2. Select option 1 (Chatbot)
3. Choose option 2 (Explanation)
4. Enter test prompt

**Input:**
- Prompt: "Explain how photosynthesis works"
- Parameters: Default

**Expected Output:**
- Response starts with "explanation|||"
- Multiple paragraphs of explanation
- Contains key terms: "chlorophyll", "sunlight", "oxygen"

**Pass/Fail Criteria:**
- Response is >100 characters
- Contains relevant scientific terms
- Properly formatted with paragraphs

### 2. Chatbot Mode - Explanation
**Input:**
```
1. Select Chatbot mode
2. Choose Explanation (2)
3. Enter message: "Explain how photosynthesis works"
```

**Expected Output:**
- Detailed explanation of photosynthesis
- Multiple paragraphs if needed
- Clear and structured response

### 3. Document Understanding
**Input:**
```
1. Select Document Understanding mode
2. Enter document text: "The quick brown fox jumps over the lazy dog."
3. Ask: "What is the main subject of this text?"
```

**Expected Output:**
- Response should identify the main subject
- Should reference the provided text
- Example: "The main subject is a fox and a dog..."

### 4. Coding Assistant
**Input:**
```
1. Select Coding Assistant mode
2. Enter: "Write a Python function to reverse a string"
```

**Expected Output:**
- Complete Python function
- Properly formatted code block
- Example usage if applicable

### 5. Automation
**Input:**
```
1. Select Automation mode
2. Enter: "Create a script to list all files in a directory"
```

**Expected Output:**
- Complete script in appropriate language
- Clear instructions for use
- Error handling included

## Parameter Testing

### 3. Temperature Parameter
**Test Case ID:** TC-101  
**Test Type:** Parameter  
**Description:** Verify temperature effect on response variation  
**Test Steps:**  
1. Launch application
2. Select Chatbot mode
3. Choose Explanation
4. Set temperature to 0.1
5. Enter prompt
6. Repeat with temperature 0.9

**Input:**
- Prompt: "Describe artificial intelligence"
- Parameters: 
  - Test 1: temperature=0.1
  - Test 2: temperature=0.9

**Expected Output:**
- Low temp: More focused, consistent responses
- High temp: More creative, varied responses

**Pass/Fail Criteria:**
- Responses differ significantly between temperatures
- No errors with either setting
- Response time < 15 seconds

### 7. Top-P (Nucleus Sampling)
**Test Cases:**
1. **Conservative (0.5)**
   - **Input:** "Write a short story about a robot" with top_p=0.5
   - **Expected:** More predictable, safer content
   - **Verify:** Limited vocabulary, common phrases

2. **Diverse (0.95)**
   - **Input:** "Write a short story about a robot" with top_p=0.95
   - **Expected:** More creative, potentially unexpected content
   - **Verify:** Broader vocabulary, more unique phrasing

### 8. Top-K (Token Selection)
**Test Cases:**
1. **Restrictive (k=10)**
   - **Input:** "Describe a futuristic city" with top_k=10
   - **Expected:** More generic, less surprising word choices
   - **Verify:** Limited to most common next tokens

2. **Permissive (k=50)**
   - **Input:** "Describe a futuristic city" with top_k=50
   - **Expected:** More diverse word choices
   - **Verify:** Includes less common but still relevant terms

### 9. Frequency Penalty
**Test Cases:**
1. **No Penalty (0.0)**
   - **Input:** "List the planets in the solar system" with frequency_penalty=0.0
   - **Expected:** May repeat information naturally

2. **High Penalty (1.0)**
   - **Input:** "List the planets in the solar system" with frequency_penalty=1.0
   - **Expected:** Avoids repetition, may rephrase information
   - **Verify:** Less repetitive than no penalty condition

### 10. Max Tokens
**Test Cases:**
1. **Short Response (max_tokens=50)**
   - **Input:** "Explain quantum computing" with max_tokens=50
   - **Expected:** Brief, concise response
   - **Verify:** Response ends naturally within token limit

2. **Long Response (max_tokens=500)**
   - **Input:** "Explain quantum computing" with max_tokens=500
   - **Expected:** Detailed, comprehensive response
   - **Verify:** Response is more thorough than short version

### 11. Parameter Interactions
**Test Cases:**
1. **High Temp + High Top-P**
   - **Input:** "Write a creative poem" with temperature=0.9, top_p=0.95
   - **Expected:** Maximum creativity and diversity

2. **Low Temp + Low Top-K**
   - **Input:** "Provide a technical definition" with temperature=0.1, top_k=10
   - **Expected:** Very focused, predictable technical language

## Parameter Edge Cases

### 12. Boundary Testing
**Test Cases:**
1. **Minimum Values**
   - **Input:** temperature=0.0, top_p=0.0, top_k=1
   - **Expected:** Most deterministic output possible
   - **Verify:** Identical inputs produce identical outputs

2. **Maximum Values**
   - **Input:** temperature=1.0, top_p=1.0, top_k=100
   - **Expected:** Maximum randomness and diversity
   - **Verify:** Output varies significantly between runs

### 13. Invalid Parameters
**Test Cases:**
1. **Out of Bounds**
   - **Input:** temperature=1.5, top_p=1.5, top_k=200
   - **Expected:** Parameters should be clamped to valid ranges
   - **Verify:** System handles gracefully without errors

2. **Type Mismatch**
   - **Input:** Non-numeric values for parameters
   - **Expected:** Clear error messages
   - **Verify:** System rejects invalid input types

## Error Handling

### 6. Invalid Input Handling
**Test Case ID:** TC-201  
**Test Type:** Edge Case  
**Description:** Verify handling of empty input  
**Test Steps:**  
1. Launch application
2. Select Chatbot mode
3. Press Enter without typing

**Input:** "" (empty string)

**Expected Output:**
- Clear error message
- Option to try again
- No application crash

**Pass/Fail Criteria:**
- Application remains stable
- User-friendly error message displayed
- Can continue using application after error

## Test Execution Log
| Test ID | Description | Parameters | Status | Notes |
|---------|-------------|------------|--------|-------|
| TC-001 | Classification Mode | Default | Pending | - |
| TC-002 | Explanation Mode | Default | Pending | - |
| TC-101 | Temperature Test | 0.1 vs 0.9 | Pending | - |
| TC-201 | Empty Input | N/A | Pending | - |

## Test Execution Notes
1. Run tests in sequence
2. Document any deviations from expected behavior
3. Record response times
4. Note any API errors or timeouts

### 9. API Errors
**Test:**
- Invalid API key
- Rate limiting
- Network issues

**Expected:**
- Clear error messages
- Graceful degradation
- Recovery options

## Performance
- Response time should be under 10 seconds for typical queries
- Memory usage should remain stable during long sessions
- Should handle multiple sequential requests without degradation

## Security
- API keys should not be logged or exposed
- User input should be properly sanitized
- No sensitive data should be stored

## Notes
- All tests should be performed with different model configurations
- Pay attention to token usage in metadata
- Verify conversation history is maintained correctly between turns
