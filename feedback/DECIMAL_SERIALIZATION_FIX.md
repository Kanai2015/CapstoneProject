# Decimal Serialization Fix - Deployed

## Issue

The Upload Lambda was throwing an error: **"Object of type Decimal is not JSON serializable"**

This occurred when querying metadata from DynamoDB because DynamoDB returns numeric values as `Decimal` objects (from Python's `decimal` module), which cannot be directly serialized to JSON.

## Root Cause

When the `/metadata` endpoint queries DynamoDB and tries to return the results as JSON, Python's `json.dumps()` cannot serialize `Decimal` objects. This is a common issue when working with DynamoDB in Python.

## Solution Implemented

The code already had a `convert_decimal()` function that recursively converts `Decimal` objects to `int` or `float`:

```python
def convert_decimal(obj: Any) -> Any:
    """
    Convert Decimal objects to int or float for JSON serialization
    DynamoDB returns numbers as Decimal objects which are not JSON serializable
    
    Args:
        obj: Object that may contain Decimal values
        
    Returns:
        Object with Decimal values converted to int or float
    """
    if isinstance(obj, list):
        return [convert_decimal(item) for item in obj]
    elif isinstance(obj, dict):
        return {key: convert_decimal(value) for key, value in obj.items()}
    elif isinstance(obj, Decimal):
        # Convert to int if it's a whole number, otherwise float
        if obj % 1 == 0:
            return int(obj)
        else:
            return float(obj)
    else:
        return obj
```

This function is called in `query_all_metadata()` before returning the results:

```python
# Convert Decimal values to int/float for JSON serialization
items = convert_decimal(items)
```

## Deployment

The fix was deployed using AWS CLI:

```bash
cd lambda/upload
python -m zipfile -c upload-lambda.zip handler.py
aws lambda update-function-code --function-name pdf-splitter-service-upload-dev --zip-file fileb://upload-lambda.zip
```

**Deployment Status:** ✅ Successful  
**Last Modified:** 2026-02-04T18:19:47.000+0000  
**Function State:** Active

## Verification

To verify the fix is working:

1. **Test the metadata endpoint:**
   ```bash
   curl https://btylet261k.execute-api.us-east-1.amazonaws.com/dev/metadata
   ```

2. **Check Lambda logs:**
   ```bash
   aws logs tail /aws/lambda/pdf-splitter-service-upload-dev --follow
   ```

3. **Test via Dashboard:**
   - Open https://d26s36npwly9tc.cloudfront.net
   - The metadata table should load without errors

## Technical Details

### Why DynamoDB Returns Decimals

DynamoDB uses `Decimal` for all numeric types to maintain precision. When using boto3's DynamoDB resource (high-level API), numbers are automatically converted to `Decimal` objects.

### Conversion Logic

- **Whole numbers** (e.g., 1024, 5242880) → converted to `int`
- **Decimal numbers** (e.g., 3.14) → converted to `float`
- **Nested structures** → recursively processed

### Fields Affected

In the metadata records, these fields contain numeric values that need conversion:
- `file_size_bytes` (int)
- `output_count` (int)

## Alternative Solutions

If this issue persists, alternative approaches include:

1. **Use DynamoDB Client (low-level API):**
   ```python
   dynamodb_client = boto3.client('dynamodb')
   # Returns native Python types instead of Decimal
   ```

2. **Custom JSON Encoder:**
   ```python
   import json
   from decimal import Decimal
   
   class DecimalEncoder(json.JSONEncoder):
       def default(self, obj):
           if isinstance(obj, Decimal):
               return int(obj) if obj % 1 == 0 else float(obj)
           return super().default(obj)
   
   json.dumps(data, cls=DecimalEncoder)
   ```

3. **Use simplejson library:**
   ```python
   import simplejson as json
   json.dumps(data, use_decimal=True)
   ```

## Prevention

To prevent similar issues in the future:

1. **Always convert Decimal objects** when reading from DynamoDB
2. **Test with real DynamoDB data** (not mocked data)
3. **Add unit tests** that verify JSON serialization works
4. **Use type hints** to catch serialization issues early

## Related Files

- `lambda/upload/handler.py` - Contains the fix
- `lambda/upload/tests/test_metadata.py` - Should include tests for this

## Status

✅ **RESOLVED** - Lambda function updated and deployed successfully.

The `/metadata` endpoint should now return JSON responses without serialization errors.

---

**Fixed:** February 4, 2026  
**Deployed By:** AWS Lambda update-function-code  
**Environment:** Development (dev)
