#pragma once
// Native MTP only. Reject optional external dflash2 without loading anything.
namespace strata::nemochonk {
struct NcDFlash2 {
 struct Config { int block_size=0, sliding_window=0, mask_token_id=0; std::vector<int> target_layer_ids; } cfg;
 const Config& config() const { return cfg; }
 bool load(const std::string&,int,int,std::string& err){err="DFlash2 unavailable in this MTP-only build";return false;}
 bool is_loaded() const {return false;}
 size_t vram_bytes() const {return 0;}
 void reset(){} void rollback(int){}
 template<class... A> void update_context(A&&...){}
 template<class... A> bool draft(A&&...){return false;}
};
}
