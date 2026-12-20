// Only the output changes. Preserve the original call, user input and display time.
export function changeResult(request, { id, copies, exit, text }) {
  const original = request.input.find((item) => item.type === 'function_call_output');
  const result = {
    ...original,
    call_id: id,
    output: original.output
      .replace('Process exited with code 0', `Process exited with code ${exit}`)
      .replace('Output:\ntool harness\n', `Output:\n${text}\n`),
  };
  const input = request.input.filter((item) => item !== original);
  return { ...request, input: input.concat(Array(Number(copies)).fill(result)) };
}

// A single-command teaching fixture. Real tools can have different output formats.
export function inspectResult(event, request) {
  const matches = request.input.filter(
    (item) => item.type === 'function_call_output' && item.call_id === event.item.call_id,
  );
  if (!matches.length) {
    return { ok: false, title: 'No matching result', reason: 'Look for the output item with the original call ID. A copy of the call itself carries no result.' };
  }
  if (matches.length > 1) {
    return { ok: false, title: 'Duplicate results', reason: 'Two outputs claim the same call. This exercise requires exactly one match, even when their text agrees.' };
  }
  const [metadata, output] = matches[0].output.split('Output:\n');
  if (!metadata.split('\n').includes('Process exited with code 0')) {
    return { ok: false, title: 'Nonzero exit status', reason: 'The result belongs to this call. Its exit status fails the success check, even if the text looks right.' };
  }
  if (output !== 'tool harness\n') {
    return { ok: false, title: 'Unexpected output', reason: 'The ID and exit status pass. Compare the actual output line with the words the command should print.' };
  }
  return { ok: true, title: 'One matching result', reason: 'The call ID matches, the exit code is zero, and the output line reads “tool harness”.' };
}
