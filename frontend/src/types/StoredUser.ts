import { OutputOf } from "@/lib/metaFetch";

type StoredUserType =
  | OutputOf<"/api/auth/login/admin/web">
  | OutputOf<"/api/auth/login/worker/web">
  | OutputOf<"/api/auth/login/broker/web">;

export default StoredUserType;