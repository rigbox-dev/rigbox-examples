// dependsOn in rig.yaml gives todo-web the API's address. Only the server calls
// it, so the API stays private.
export const API_URL = process.env.RIGBOX_TODO_API_URL;

export type Todo = {
  id: number;
  title: string;
  done: boolean;
  created_at: string;
};

export async function fetchTodos(): Promise<Todo[]> {
  const res = await fetch(`${API_URL}/todos`, { cache: "no-store" });
  if (!res.ok) throw new Error(`todo-api ${res.status}`);
  return res.json();
}
