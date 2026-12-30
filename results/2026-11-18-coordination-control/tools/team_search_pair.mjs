var __create = Object.create;
var __defProp = Object.defineProperty;
var __getOwnPropDesc = Object.getOwnPropertyDescriptor;
var __getOwnPropNames = Object.getOwnPropertyNames;
var __getProtoOf = Object.getPrototypeOf;
var __hasOwnProp = Object.prototype.hasOwnProperty;
var __glob = (map) => (path) => {
  var fn = map[path];
  if (fn) return fn();
  throw new Error("Module not found in bundle: " + path);
};
var __commonJS = (cb, mod) => function __require() {
  return mod || (0, cb[__getOwnPropNames(cb)[0]])((mod = { exports: {} }).exports, mod), mod.exports;
};
var __copyProps = (to, from, except, desc) => {
  if (from && typeof from === "object" || typeof from === "function") {
    for (let key of __getOwnPropNames(from))
      if (!__hasOwnProp.call(to, key) && key !== except)
        __defProp(to, key, { get: () => from[key], enumerable: !(desc = __getOwnPropDesc(from, key)) || desc.enumerable });
  }
  return to;
};
var __toESM = (mod, isNodeMode, target) => (target = mod != null ? __create(__getProtoOf(mod)) : {}, __copyProps(
  // If the importer is in node compatibility mode or this is not an ESM
  // file that has been converted to a CommonJS file using a Babel-
  // compatible transform (i.e. "__esModule" has not been set), then set
  // "default" to the CommonJS "module.exports" for node compatibility.
  isNodeMode || !mod || !mod.__esModule ? __defProp(target, "default", { value: mod, enumerable: true }) : target,
  mod
));

// ../battle-city/src/stages/stage-1.json
var require_stage_1 = __commonJS({
  "../battle-city/src/stages/stage-1.json"(exports, module) {
    module.exports = {
      name: "1",
      difficulty: 1,
      map: [
        "X  X  X  X  X  X  X  X  X  X  X  X  X  ",
        "X  Bf X  Bf X  Bf X  Bf X  Bf X  Bf X  ",
        "X  Bf X  Bf X  Bf X  Bf X  Bf X  Bf X  ",
        "X  Bf X  Bf X  Bf Tf Bf X  Bf X  Bf X  ",
        "X  Bf X  Bf X  B3 X  B3 X  Bf X  Bf X  ",
        "X  B3 X  B3 X  Bc X  Bc X  B3 X  B3 X  ",
        "Bc X  Bc Bc X  B3 X  B3 X  Bc Bc X  Bc ",
        "T3 X  B3 B3 X  Bc X  Bc X  B3 B3 X  T3 ",
        "X  Bc X  Bc X  Bf Bf Bf X  Bc X  Bc X  ",
        "X  Bf X  Bf X  Bf X  Bf X  Bf X  Bf X  ",
        "X  Bf X  Bf X  B3 X  B3 X  Bf X  Bf X  ",
        "X  Bf X  Bf X  B8 Bc B4 X  Bf X  Bf X  ",
        "X  X  X  X  X  Ba E  B5 X  X  X  X  X  "
      ],
      bots: ["18*basic", "2*fast"]
    };
  }
});

// ../battle-city/src/stages/stage-10.json
var require_stage_10 = __commonJS({
  "../battle-city/src/stages/stage-10.json"(exports, module) {
    module.exports = {
      name: "10",
      difficulty: 1,
      map: [
        "X  X  X  X  X  X  X  X  X  X  X  X  X  ",
        "X  Ba B3 Bf X  X  X  X  X  X  Bf B3 B5 ",
        "Ba B3 X  X  Bf X  F  F  X  Bf X  X  Ba ",
        "Bf X  X  X  Bf F  F  F  F  Bf X  X  Ba ",
        "Bf X  X  X  Bf F  Tf Tf F  Bf X  X  Bf ",
        "Ba Bc Bc Bf R  R  R  R  R  R  Bf Bf Bf ",
        "X  Bf Bf Bf Tf Tf Bf Tf Tf Bf Bf Bf B5 ",
        "X  X  Bf Bf Tf X  Bf X  Tf Bf Bf B5 X  ",
        "X  X  Bf Bf Bf Bf Bf Bf Bf Bf Bf B5 X  ",
        "Bf F  B3 B3 B3 Tf Tf B3 B3 B3 B3 F  Bf ",
        "Bf F  F  F  F  F  F  F  F  F  F  F  Bf ",
        "X  X  F  F  F  B8 Bc B4 F  F  F  F  X  ",
        "X  X  X  B5 X  Ba E  B5 X  X  B5 X  X  "
      ],
      bots: ["12*basic", "2*fast", "4*power", "2*armor"]
    };
  }
});

// ../battle-city/src/stages/stage-11.json
var require_stage_11 = __commonJS({
  "../battle-city/src/stages/stage-11.json"(exports, module) {
    module.exports = {
      name: "11",
      difficulty: 2,
      map: [
        "X  X  X  X  X  Tf X  Bf X  Bf Bf X  X  ",
        "X  Ba Bf Bf Bf Bf X  Bf X  X  X  X  X  ",
        "X  X  X  B5 X  Bf X  Bf Bf X  F  F  F  ",
        "X  Ba X  X  X  X  X  Tf X  F  F  F  F  ",
        "X  Ba X  Bf Bf Bf Tf Bf Bf F  F  B3 Tf ",
        "X  B3 B3 B3 Tf X  X  Bf X  F  F  X  Ba ",
        "Ba Bf Bf Bf X  Tf F  F  F  F  F  X  X  ",
        "X  X  X  Tf X  X  F  F  F  F  F  Bf X  ",
        "Tf Bf X  F  F  F  F  Tf F  F  F  Bf X  ",
        "Ba Bf F  F  F  F  F  X  X  X  X  Bf B5 ",
        "X  Bf F  F  X  X  X  X  T3 Bf Bf Bf X  ",
        "X  X  F  F  X  B8 Bc B4 X  Bf X  Ba X  ",
        "X  Bc F  F  X  Ba E  B5 X  X  X  X  X  "
      ],
      bots: ["5*fast", "6*armor", "4*power", "5*fast"]
    };
  }
});

// ../battle-city/src/stages/stage-12.json
var require_stage_12 = __commonJS({
  "../battle-city/src/stages/stage-12.json"(exports, module) {
    module.exports = {
      name: "12",
      difficulty: 1,
      map: [
        "X  X  X  X  X  X  X  Bf Bf Bf X  X  X  ",
        "X  Bf Bf Bf Bc X  Bc X  X  Bf X  X  X  ",
        "X  X  X  X  Bf X  B3 X  X  X  X  Bf Bf ",
        "X  R  R  R  R  R  X  Bf B5 X  X  Bf T3 ",
        "X  X  Tc Tc Tc R  X  Bf X  Tf T5 Bf X  ",
        "Bf X  Bf Bf Bf R  R  R  X  R  Bf Bf X  ",
        "X  X  X  X  Tf R  X  X  X  R  T3 X  X  ",
        "R  R  R  X  R  R  Bf Bf X  R  X  X  X  ",
        "X  X  X  X  X  Bf T3 T3 X  R  R  R  X  ",
        "Bf Bf Bf X  X  X  X  X  X  X  X  X  X  ",
        "X  X  Bf X  T3 T3 X  X  X  Bf Bf X  Ba ",
        "Bf X  X  X  X  B8 Bc B4 X  Bf X  X  Bf ",
        "X  X  X  X  X  Ba E  B5 X  X  X  X  X  "
      ],
      bots: ["8*power", "6*fast", "6*armor"]
    };
  }
});

// ../battle-city/src/stages/stage-13.json
var require_stage_13 = __commonJS({
  "../battle-city/src/stages/stage-13.json"(exports, module) {
    module.exports = {
      name: "13",
      difficulty: 3,
      map: [
        "X  X  X  X  Bc X  X  X  Bc X  X  X  X  ",
        "X  Bf Bf Bf Bf X  X  X  Bf Bf Bf Bf X  ",
        "X  Bf X  X  X  X  Bf X  X  X  X  Tf X  ",
        "X  Tf X  Bf B3 X  X  X  B3 Bf X  Bf Bf ",
        "X  Bf X  B5 F  Tc Tf Tc F  Ba X  Tf Bf ",
        "X  B3 X  X  F  F  F  F  F  X  X  T3 Bf ",
        "Bf Tc X  X  F  F  F  F  F  X  X  Bc Bf ",
        "Bf Tf X  B5 F  T3 Tf T3 F  Ba X  Bf X  ",
        "Bf Bf X  Bf Bc X  X  X  Bc Bf X  Tf X  ",
        "Bf Tf X  X  X  X  Bf X  X  X  X  Bf X  ",
        "Bf Bf Bf Bf Bf X  X  X  Bf Bf Bf Tf Tf ",
        "Bf Bf X  X  B3 B8 Bc B4 B3 X  X  Bf X  ",
        "Bf Bf X  X  X  Ba E  B5 X  X  X  X  X  "
      ],
      bots: ["8*power", "8*fast", "4*armor"]
    };
  }
});

// ../battle-city/src/stages/stage-14.json
var require_stage_14 = __commonJS({
  "../battle-city/src/stages/stage-14.json"(exports, module) {
    module.exports = {
      name: "14",
      difficulty: 3,
      map: [
        "X  X  X  X  X  X  X  X  X  X  X  X  X  ",
        "F  F  X  X  Bc Bf Bf Bf Bc X  X  F  F  ",
        "F  X  X  Ba Bf Bf Bf Bf Bf B5 X  X  F  ",
        "X  X  X  Bf Bf F  Bf F  Bf Bf X  X  X  ",
        "X  X  X  Bf F  F  Bf F  F  Bf X  X  X  ",
        "F  X  X  Bf Bf Bf Bf Bf Bf Bf X  X  F  ",
        "F  F  X  X  Bf F  Bf F  Bf X  X  F  F  ",
        "R  R  R  X  Bf Bf Bf Bf Bf X  R  R  R  ",
        "X  X  X  X  Ba Ba Ba Ba Ba X  X  X  X  ",
        "X  X  X  X  B5 B5 B5 B5 B5 X  X  X  X  ",
        "Ta Ta Ta X  X  X  X  X  X  X  T5 T5 T5 ",
        "B5 B5 B5 X  X  B8 Bc B4 X  X  Ba Ba Ba ",
        "T5 T5 T5 Ta X  Ba E  B5 X  T5 Ta Ta Ta "
      ],
      bots: ["10*power", "4*fast", "6*armor"]
    };
  }
});

// ../battle-city/src/stages/stage-15.json
var require_stage_15 = __commonJS({
  "../battle-city/src/stages/stage-15.json"(exports, module) {
    module.exports = {
      name: "15",
      difficulty: 2,
      map: [
        "X  X  X  X  Bf Bf X  X  Bf X  X  X  X  ",
        "X  F  F  Bf Bf X  X  X  Bf X  X  X  X  ",
        "F  F  F  F  F  F  F  F  Bf Bf X  X  X  ",
        "F  T3 Bf F  Bf Bf Bf F  F  F  F  Bf Tf ",
        "F  F  Bf F  F  F  T3 F  F  Bf T5 Bf X  ",
        "X  F  F  Bf Tc F  F  F  F  Bf X  Bf X  ",
        "X  Bf Bf Bf Bf Bf F  F  Bf Bf B5 F  F  ",
        "Ta T3 Bf Bf X  X  X  Bf B3 X  X  X  F  ",
        "X  Bf X  Bf X  Tc Bc B3 F  F  Bf B5 F  ",
        "X  Bf X  X  Ba Bf B3 F  F  Bf X  X  F  ",
        "X  Bf Bf B5 Ba B3 F  F  Bc F  Bf F  F  ",
        "X  X  Bf X  F  B8 Bc B4 Bf F  B3 F  X  ",
        "X  X  B3 X  X  Ba E  B5 X  F  F  F  X  "
      ],
      bots: ["2*basic", "10*fast", "8*armor"]
    };
  }
});

// ../battle-city/src/stages/stage-16.json
var require_stage_16 = __commonJS({
  "../battle-city/src/stages/stage-16.json"(exports, module) {
    module.exports = {
      name: "16",
      difficulty: 1,
      map: [
        "X  X  X  X  X  X  X  X  X  X  X  X  X  ",
        "X  X  Tf F  Tf X  X  X  X  X  X  X  X  ",
        "X  X  X  F  X  F  Tc X  X  X  X  X  X  ",
        "X  F  X  X  X  X  F  Bc X  X  X  X  X  ",
        "X  F  F  X  X  F  X  F  Tc X  X  X  X  ",
        "X  F  X  F  X  F  X  X  F  Bc X  X  X  ",
        "X  F  X  X  F  X  X  X  F  F  Tc X  X  ",
        "X  X  F  X  X  X  X  F  F  F  F  Bc X  ",
        "X  X  X  F  X  X  F  X  F  F  F  F  X  ",
        "Bf X  X  X  X  X  F  X  X  F  F  F  Tf ",
        "Bf Bf X  X  X  X  X  F  X  F  F  F  F  ",
        "Tf Bf Bf X  X  B8 Bc B4 F  X  F  F  F  ",
        "Tf Tf Bf Bf X  Ba E  B5 F  X  X  F  F  "
      ],
      bots: ["16*basic", "2*fast", "2*armor"]
    };
  }
});

// ../battle-city/src/stages/stage-17.json
var require_stage_17 = __commonJS({
  "../battle-city/src/stages/stage-17.json"(exports, module) {
    module.exports = {
      name: "17",
      difficulty: 2,
      map: [
        "X  X  X  X  Bc X  X  X  X  X  Bc X  X  ",
        "X  Bf X  Bf Bf X  X  S  S  S  Bf Bf X  ",
        "X  Bf X  X  Bf X  Tf S  S  S  S  S  X  ",
        "S  S  S  T5 Bf X  X  Bf S  S  S  S  X  ",
        "S  S  S  S  S  S  Bf Bf Ba B5 X  X  X  ",
        "X  X  Ta S  S  S  S  Bf Ba B5 X  T3 T3 ",
        "Bf Bf Bf Bf S  S  S  S  S  S  S  Bf Bf ",
        "X  X  X  Bf Bf S  S  S  S  T5 X  X  X  ",
        "X  Bf Bf Bf X  S  S  S  Bf Bf X  Bf X  ",
        "S  S  S  Bf S  X  X  X  X  Bf X  Bf X  ",
        "S  S  S  S  S  T3 X  T3 X  X  Bc Bf X  ",
        "Bf S  S  S  S  B8 Bc B4 X  Bf X  X  X  ",
        "Bf Bf T5 X  X  Ba E  B5 X  Bf X  Bf X  "
      ],
      bots: ["2*armor", "2*fast", "8*armor", "8*basic"]
    };
  }
});

// ../battle-city/src/stages/stage-18.json
var require_stage_18 = __commonJS({
  "../battle-city/src/stages/stage-18.json"(exports, module) {
    module.exports = {
      name: "18",
      difficulty: 2,
      map: [
        "X  X  X  X  X  X  X  X  Tf Tf Tf F  X  ",
        "X  Bf X  X  X  X  X  X  Tf X  X  Tf X  ",
        "Bf F  Bf X  X  X  Bf Bf Bf Bf X  Tf X  ",
        "X  Bf F  Bf X  X  Bf X  F  Bf Tf Tf X  ",
        "X  X  Bf X  F  Tf Bf F  X  Bf X  X  X  ",
        "X  X  X  X  Tf X  Bf Tf Bf Bf X  X  X  ",
        "X  X  Bf Bf Tf Bf X  Tf X  X  X  X  X  ",
        "X  X  Bf X  F  Bf Tf F  X  X  X  X  X  ",
        "Tf Tf Tf F  X  Bf X  X  Bf Bf X  X  X  ",
        "Tf X  Bf Bf Bf Bf X  X  Bf Tf Tf X  X  ",
        "Tf X  X  Tf X  X  X  X  X  Tf Bf Bf X  ",
        "F  Tf Tf Tf X  B8 Bc B4 X  X  Bf Tf Tf ",
        "X  X  X  X  X  Ba E  B5 X  X  X  Tf Tf "
      ],
      bots: ["4*armor", "2*basic", "6*power", "8*fast"]
    };
  }
});

// ../battle-city/src/stages/stage-19.json
var require_stage_19 = __commonJS({
  "../battle-city/src/stages/stage-19.json"(exports, module) {
    module.exports = {
      name: "19",
      difficulty: 3,
      map: [
        "X  Bf X  Bf X  Bf X  Bf X  Bf X  Bf X  ",
        "X  Bf X  Bf X  Bf X  Bf X  Bf X  Bf X  ",
        "X  T3 X  T3 X  T3 X  T3 X  T3 X  T3 X  ",
        "Bc X  Bc X  Bf X  X  X  Bf X  Bc X  Bc ",
        "Bf X  Bf B3 Bf X  Bf X  Bf B3 Bf X  Bf ",
        "T3 X  T3 X  Tf X  T3 X  Tf X  T3 X  T3 ",
        "F  F  X  X  Bf X  F  X  Bf X  X  F  F  ",
        "F  F  F  F  Bf B3 F  B3 Bf F  F  F  F  ",
        "F  F  F  F  F  F  F  F  F  F  F  F  F  ",
        "Bc X  Bc X  Bf F  F  F  Bf X  Bc X  Bc ",
        "X  Bf X  Bf X  X  F  X  X  Bf X  Bf X  ",
        "X  Bf X  Bf X  B8 Bc B4 X  Bf X  Bf X  ",
        "X  B3 X  B3 X  Ba E  B5 X  B3 X  B3 X  "
      ],
      bots: ["4*fast", "8*armor", "4*basic", "4*power"]
    };
  }
});

// ../battle-city/src/stages/stage-2.json
var require_stage_2 = __commonJS({
  "../battle-city/src/stages/stage-2.json"(exports, module) {
    module.exports = {
      name: "2",
      difficulty: 1,
      map: [
        "X  X  X  Tf X  X  X  Tf X  X  X  X  X  ",
        "X  B3 X  Tf X  X  X  Bf X  Bf X  Bf X  ",
        "X  Bf X  X  X  X  Bf BF X  Bf Tf BF X  ",
        "X  X  X  Bf X  X  X  X  X  Tf X  X  X  ",
        "F  X  X  BF X  X  TF X  X  BF F  BF TF ",
        "F  F  X  X  X  BF X  X  TF X  F  X  X  ",
        "X  BF BF BF F  F  F  TF X  X  F  BF X  ",
        "X  X  X  TF F  BF X  BF X  BF X  BF X  ",
        "TF BF X  TF X  BF X  BF X  X  X  BF X  ",
        "X  BF X  BF X  BF BF BF X  BF TF BF X  ",
        "X  BF X  BF X  BF BF BF X  X  X  X  X  ",
        "X  BF X  X  X  B8 BC B4 X  BF X  BF X  ",
        "X  BF X  BF X  BA EE B5 X  BF BF BF X  "
      ],
      bots: ["2*armor", "4*fast", "14*basic"]
    };
  }
});

// ../battle-city/src/stages/stage-20.json
var require_stage_20 = __commonJS({
  "../battle-city/src/stages/stage-20.json"(exports, module) {
    module.exports = {
      name: "20",
      difficulty: 4,
      map: [
        "X  X  X  R  X  Bf X  X  Bf X  Bf X  X  ",
        "X  X  X  X  X  X  X  X  Bf X  Tf X  X  ",
        "X  X  X  R  X  Bc Tf X  Bf X  Bf X  X  ",
        "T3 X  Bf R  X  Tf X  Bc B3 X  Bf X  X  ",
        "X  X  Bf R  X  X  X  Bf X  X  X  X  X  ",
        "Bf X  Bf R  R  X  R  R  R  R  X  X  Bf ",
        "X  X  X  Bc X  X  X  F  X  R  X  T3 T3 ",
        "Bf Bf Ba Bf X  Tf F  F  F  R  X  Bc Bc ",
        "B3 X  Ba X  X  Bf F  F  F  R  X  Bf X  ",
        "X  Tc X  X  X  Bf X  F  X  R  X  F  X  ",
        "X  Bf X  Tc X  B3 B3 B3 X  X  F  F  F  ",
        "X  Bf X  Bf X  B8 Bc B4 X  R  F  F  F  ",
        "X  X  X  X  X  Ba E  B5 X  R  X  F  X  "
      ],
      bots: ["8*fast", "2*basic", "2*power", "8*armor"]
    };
  }
});

// ../battle-city/src/stages/stage-21.json
var require_stage_21 = __commonJS({
  "../battle-city/src/stages/stage-21.json"(exports, module) {
    module.exports = {
      name: "21",
      difficulty: 3,
      map: [
        "X  X  X  Bc Bc Bc X  X  Bc X  X  X  X  ",
        "X  Bc Bf Bf Bf Bf Bf Bf Bf Bf X  X  X  ",
        "X  F  F  F  F  F  F  F  F  Bf Bf X  X  ",
        "F  F  X  X  X  X  X  X  F  F  Bf Bf X  ",
        "F  X  Tf X  X  Tf X  X  X  F  F  F  X  ",
        "F  X  Tf X  X  Tf X  X  X  F  F  F  X  ",
        "F  X  X  F  X  X  X  X  F  F  Bf Bf B5 ",
        "F  F  F  F  F  F  F  F  F  Bf Bf Bf B5 ",
        "Bf F  F  Bf Bf F  F  F  Bf Bf Bf Bf X  ",
        "X  Bf Bf Bf Bf Bf Bf Bf Bf Bf Bf X  Tf ",
        "Tf X  Bf Tf Bf Bf Bf Bf Bf Bf B5 X  Tf ",
        "X  Tf Bf B3 Tf B8 Bc B4 Bf Bf Tf Tf Tf ",
        "X  X  X  X  X  Ba E  B5 X  X  X  X  X  "
      ],
      bots: ["8*power", "2*fast", "6*basic", "4*armor"]
    };
  }
});

// ../battle-city/src/stages/stage-22.json
var require_stage_22 = __commonJS({
  "../battle-city/src/stages/stage-22.json"(exports, module) {
    module.exports = {
      name: "22",
      difficulty: 3,
      map: [
        "X  X  X  X  X  F  X  X  X  X  X  X  X  ",
        "X  X  X  X  F  Tf F  X  X  X  X  X  X  ",
        "X  X  F  X  X  F  X  X  F  F  X  X  X  ",
        "X  F  Bf F  X  X  X  F  Bf Bf F  X  X  ",
        "X  X  F  Bf F  X  X  X  F  F  X  X  F  ",
        "F  X  X  F  X  X  F  X  X  X  X  F  Tf ",
        "Bf F  X  X  X  F  Tf F  X  X  F  X  F  ",
        "Tf Bf F  X  X  X  F  X  X  F  Tf F  X  ",
        "Bf F  X  X  F  X  X  X  F  X  F  X  X  ",
        "F  X  X  F  Bf F  X  F  Bf F  X  X  X  ",
        "X  X  X  F  Bf F  X  X  F  X  X  F  X  ",
        "X  F  X  X  F  B8 Bc B4 X  X  F  Tf F  ",
        "F  Tf F  X  X  Ba E  B5 X  F  Bf F  X  "
      ],
      bots: ["8*fast", "6*basic", "2*power", "4*armor"]
    };
  }
});

// ../battle-city/src/stages/stage-23.json
var require_stage_23 = __commonJS({
  "../battle-city/src/stages/stage-23.json"(exports, module) {
    module.exports = {
      name: "23",
      difficulty: 2,
      map: [
        "X  X  X  X  X  X  X  X  X  X  X  X  X  ",
        "X  X  X  X  X  Tf Tf X  X  X  X  X  X  ",
        "X  X  X  X  X  X  Tf X  X  X  X  X  X  ",
        "X  Tf Tf F  F  Bf Tf Bf F  F  Tf Tf X  ",
        "X  X  X  Tf F  F  Tf F  F  Tf X  X  X  ",
        "F  X  X  X  Tf F  F  F  Tf X  X  X  F  ",
        "Tf F  X  X  X  F  F  F  X  X  X  F  Tf ",
        "F  X  X  X  Tc T3 F  T3 Tc X  X  X  F  ",
        "X  X  X  X  Tf X  Tc X  Tf X  X  X  X  ",
        "X  X  X  Tf X  X  Tf X  X  Tf X  X  X  ",
        "X  X  X  X  X  X  X  X  X  X  X  X  X  ",
        "X  X  X  X  X  B8 Bc B4 X  X  X  X  X  ",
        "X  X  Tf X  X  Ba E  B5 X  X  Tf X  X  "
      ],
      bots: ["6*armor", "4*power", "10*fast"]
    };
  }
});

// ../battle-city/src/stages/stage-24.json
var require_stage_24 = __commonJS({
  "../battle-city/src/stages/stage-24.json"(exports, module) {
    module.exports = {
      name: "24",
      difficulty: 3,
      map: [
        "X  X  Tf X  Bf T3 X  X  X  X  Ba X  X  ",
        "X  X  Bf X  Bf F  X  B3 Bf Bf Bf X  X  ",
        "X  F  F  X  Bf F  Ba B5 X  X  X  Tf Tf ",
        "F  F  F  F  F  F  Bf Bf Bf X  Ba Bf X  ",
        "X  X  F  F  Bc Bc T3 Bf X  Ba Bf B3 Ba ",
        "Bf T3 X  Bc B3 B3 X  X  X  Bf B3 X  Ba ",
        "Ba X  Bc Bf S  S  S  S  S  S  S  S  S  ",
        "Ba X  B3 X  S  S  S  S  S  S  S  S  S  ",
        "X  X  Tf X  S  S  S  S  S  S  S  S  S  ",
        "Bf X  Bf X  S  S  S  S  S  S  S  S  S  ",
        "Ba X  Bf X  S  S  S  S  S  S  S  S  S  ",
        "Ba X  Bf X  X  B8 Bc B4 S  S  S  S  S  ",
        "X  X  B3 X  X  Ba E  B5 X  S  S  S  S  "
      ],
      bots: ["4*power", "2*armor", "4*fast", "10*basic"]
    };
  }
});

// ../battle-city/src/stages/stage-25.json
var require_stage_25 = __commonJS({
  "../battle-city/src/stages/stage-25.json"(exports, module) {
    module.exports = {
      name: "25",
      difficulty: 3,
      map: [
        "X  X  X  Tf X  Bf X  Bf X  Bf X  Tf X  ",
        "X  Bf X  Bf X  X  X  X  X  Tf X  X  X  ",
        "X  Bf X  Bf X  X  Tf X  X  Tf X  Tf Tf ",
        "X  Bf X  X  X  Bf X  Tf Bf X  X  X  Tf ",
        "X  X  X  X  Bf Bf X  Bf Bf X  Tf X  X  ",
        "X  X  Tf X  Bf X  X  Bf Bf X  Bf Bf X  ",
        "Tf X  Tf X  X  Bf X  Tf X  X  Tf Bf X  ",
        "X  X  Bf Bf X  Bf X  X  X  Bf Tf X  X  ",
        "X  Tf Bf Bf X  Bf Bf X  Bf Bf X  X  Bf ",
        "X  Bf X  X  X  Bf Tf X  X  X  X  Bf Bf ",
        "X  X  X  Bf X  Bf Bf Tf X  Tf X  X  Bf ",
        "Bf X  Bf Bf X  B8 Bc B4 X  Bf Tf X  X  ",
        "Bf X  Bf X  X  Ba E  B5 X  Bf Bf Bf X  "
      ],
      bots: ["2*power", "8*fast", "10*armor"]
    };
  }
});

// ../battle-city/src/stages/stage-26.json
var require_stage_26 = __commonJS({
  "../battle-city/src/stages/stage-26.json"(exports, module) {
    module.exports = {
      name: "26",
      difficulty: 2,
      map: [
        "X  X  R  R  X  X  X  X  X  X  X  X  X  ",
        "Tc X  X  R  F  X  B5 X  X  X  X  X  X  ",
        "F  Tc X  X  X  X  T5 X  B5 X  R  R  X  ",
        "F  F  X  T3 Bc Ba X  X  T5 F  R  X  X  ",
        "F  F  F  X  X  Tf Bc Ba X  X  X  X  Tc ",
        "F  F  T3 Tc X  Ba X  Tf Bc X  X  Tc F  ",
        "F  T3 X  X  B3 Tf X  Ba X  T3 X  F  F  ",
        "X  X  X  X  X  B5 B3 Tf X  X  F  F  F  ",
        "X  X  R  F  Ta X  X  B5 B3 Tc T3 F  F  ",
        "X  R  R  X  Ba X  Ta X  X  X  X  X  F  ",
        "X  X  X  X  X  X  Ba X  F  R  X  X  T3 ",
        "Tf X  X  X  X  B8 Bc B4 X  R  R  X  X  ",
        "Tf Tf X  X  X  Ba E  B5 X  X  X  X  Tf "
      ],
      bots: ["6*fast", "6*armor", "4*basic", "4*power"]
    };
  }
});

// ../battle-city/src/stages/stage-27.json
var require_stage_27 = __commonJS({
  "../battle-city/src/stages/stage-27.json"(exports, module) {
    module.exports = {
      name: "27",
      difficulty: 4,
      map: [
        "X  X  X  X  Tf X  X  X  X  X  X  X  X  ",
        "Tf Tf X  X  Tf X  X  Tf Tf X  X  X  X  ",
        "X  Tf X  X  Tf X  X  X  Tf X  Tf Tf F  ",
        "X  Tf X  X  Tf Tf Tf X  F  X  Tf X  X  ",
        "X  Bf X  X  X  X  Tf X  Tf Tf Tf X  X  ",
        "F  Tf Tf X  Tf Bf Tf Bf Bf X  X  X  X  ",
        "X  X  Tf F  Tf F  X  X  Bf X  X  Tf Tf ",
        "X  X  Tf X  X  F  X  X  Tf X  X  Tf X  ",
        "X  X  Bf X  X  Tf X  X  Tf Tf Bf Tf X  ",
        "F  Tf Tf Tf F  F  Bf Tf Tf X  Bf Tf X  ",
        "X  X  X  Bf X  X  X  X  F  F  X  Bf X  ",
        "X  X  X  Tf X  B8 Bc B4 X  F  X  Bf X  ",
        "X  X  X  Tf X  Ba E  B5 X  Tf X  Bf X  "
      ],
      bots: ["2*power", "8*armor", "8*fast", "2*basic"]
    };
  }
});

// ../battle-city/src/stages/stage-28.json
var require_stage_28 = __commonJS({
  "../battle-city/src/stages/stage-28.json"(exports, module) {
    module.exports = {
      name: "28",
      difficulty: 3,
      map: [
        "X  X  X  X  X  X  X  X  X  X  Ta T5 X  ",
        "X  X  X  X  X  X  Tc X  X  X  Tf X  X  ",
        "X  X  X  X  X  Bc F  Bc X  Bf B5 X  X  ",
        "X  X  X  X  Tc F  F  F  Tc Bf B5 X  X  ",
        "X  X  X  Bc F  F  S  F  F  Bf B5 X  X  ",
        "X  X  Tc F  F  S  S  S  F  F  B5 X  X  ",
        "X  Bc F  F  S  S  S  S  S  F  F  Bc X  ",
        "Tc F  F  S  S  S  S  S  S  S  F  F  Tc ",
        "F  F  S  S  S  S  S  S  S  S  S  F  F  ",
        "X  F  S  S  S  S  S  S  S  S  S  F  X  ",
        "X  F  S  S  S  S  S  S  S  S  S  F  X  ",
        "X  F  S  S  S  B8 Bc B4 S  S  S  F  X  ",
        "X  F  S  S  X  Ba E  B5 X  S  S  F  X  "
      ],
      bots: ["2*fast", "1*armor", "15*basic", "2*power"]
    };
  }
});

// ../battle-city/src/stages/stage-29.json
var require_stage_29 = __commonJS({
  "../battle-city/src/stages/stage-29.json"(exports, module) {
    module.exports = {
      name: "29",
      difficulty: 3,
      map: [
        "X  X  X  X  X  X  X  X  X  X  Bf X  X  ",
        "X  Bf R  R  X  Tf X  Bf X  X  X  X  X  ",
        "X  X  R  R  Bf F  F  F  R  R  X  Tf X  ",
        "X  X  X  X  X  F  F  F  R  R  Bf X  X  ",
        "X  Tf X  X  R  R  X  F  X  X  X  X  X  ",
        "F  F  Bf X  R  R  Tf X  X  X  X  Bf X  ",
        "F  F  F  X  X  X  X  X  X  Tf X  X  Tf ",
        "X  Bf R  R  X  Bf X  X  X  X  X  X  X  ",
        "Tf X  R  R  F  F  R  R  F  F  X  Bf X  ",
        "X  X  X  X  F  X  R  R  F  F  R  R  X  ",
        "X  X  X  Tf F  X  X  X  F  F  R  R  X  ",
        "X  X  Bf X  Bf B8 Bc B4 X  X  X  X  X  ",
        "Bf X  X  X  X  Ba E  B5 X  Bf Tf X  X  "
      ],
      bots: ["10*power", "4*fast", "6*armor"]
    };
  }
});

// ../battle-city/src/stages/stage-3.json
var require_stage_3 = __commonJS({
  "../battle-city/src/stages/stage-3.json"(exports, module) {
    module.exports = {
      name: "3",
      difficulty: 1,
      map: [
        "X  X  X  X  BF X  X  X  BF X  X  X  X  ",
        "X  F  F  F  BF X  X  X  X  X  TC TC TC ",
        "BF F  F  F  X  X  X  X  X  X  X  X  X  ",
        "F  F  F  F  X  X  X  BF X  BF BF BF B5 ",
        "F  F  F  F  BF BF BF B3 X  BF X  BA X  ",
        "F  F  F  F  X  X  BF X  X  X  X  BA X  ",
        "X  F  X  X  X  X  TF TF TF X  X  F  X  ",
        "X  BC X  BF X  X  X  X  X  F  F  F  F  ",
        "BF B5 BA BF B5 BC B3 B3 B3 F  F  F  F  ",
        "X  X  X  X  X  BF X  BC BC F  F  F  F  ",
        "BF X  X  T5 X  X  X  B3 B3 F  F  F  X  ",
        "BF BF X  T5 X  B8 BC B4 X  F  F  F  X  ",
        "TF BF BF X  X  BA EE B5 X  BF X  X  X  "
      ],
      bots: ["14*basic", "4*fast", "2*armor"]
    };
  }
});

// ../battle-city/src/stages/stage-30.json
var require_stage_30 = __commonJS({
  "../battle-city/src/stages/stage-30.json"(exports, module) {
    module.exports = {
      name: "30",
      difficulty: 2,
      map: [
        "X  X  X  X  X  X  X  X  X  X  X  X  X  ",
        "X  X  X  X  X  Bc Bc X  X  X  Tc X  X  ",
        "X  Tc Tc X  Bc F  F  Tc X  Bc F  Bc X  ",
        "Bc F  F  Bc F  F  F  F  Bc F  F  F  Bc ",
        "F  F  F  F  F  F  F  F  F  F  F  F  F  ",
        "Tf F  R  F  F  F  F  F  R  F  F  F  F  ",
        "F  F  R  R  R  F  F  F  R  R  R  F  Tf ",
        "F  F  F  F  R  F  Tf F  F  F  R  F  F  ",
        "F  F  F  F  F  F  F  F  F  F  F  F  F  ",
        "F  F  F  F  F  B3 B3 F  F  F  F  F  T3 ",
        "T3 F  F  F  B3 X  X  B3 F  F  F  T3 X  ",
        "X  T3 B3 B3 X  B8 Bc B4 B3 B3 B3 X  X  ",
        "X  X  X  X  X  Ba E  B5 X  X  X  X  X  "
      ],
      bots: ["4*basic", "8*fast", "4*power", "4*armor"]
    };
  }
});

// ../battle-city/src/stages/stage-31.json
var require_stage_31 = __commonJS({
  "../battle-city/src/stages/stage-31.json"(exports, module) {
    module.exports = {
      name: "31",
      difficulty: 2,
      map: [
        "X  X  X  R  X  X  X  X  R  X  X  X  X  ",
        "R  R  X  R  X  R  R  R  R  X  R  R  R  ",
        "F  F  Bf X  X  Bf X  X  R  X  R  F  R  ",
        "F  R  R  R  R  X  Tf X  X  Bf F  F  F  ",
        "F  F  X  R  X  X  R  X  R  R  R  R  F  ",
        "R  R  X  R  X  R  R  X  X  R  X  X  X  ",
        "X  X  Bf F  Bf X  Bf F  X  R  X  X  R  ",
        "X  R  R  F  R  R  R  R  X  F  Bf X  R  ",
        "Bf X  X  Bf X  X  R  X  F  F  R  X  R  ",
        "R  R  X  R  R  X  R  Bf R  R  R  X  X  ",
        "X  X  Bf X  F  F  X  X  F  R  X  X  R  ",
        "X  R  R  R  F  B8 Bc B4 X  R  X  R  R  ",
        "X  R  X  X  X  Ba E  B5 X  X  X  X  X  "
      ],
      bots: ["3*power", "8*fast", "6*armor", "3*power"]
    };
  }
});

// ../battle-city/src/stages/stage-32.json
var require_stage_32 = __commonJS({
  "../battle-city/src/stages/stage-32.json"(exports, module) {
    module.exports = {
      name: "32",
      difficulty: 3,
      map: [
        "S  S  S  S  S  S  X  S  S  S  S  S  S  ",
        "S  S  S  S  S  S  S  S  S  S  S  S  S  ",
        "S  S  S  Bf S  S  S  S  S  Bf S  S  S  ",
        "S  Bf X  Bf X  Bf S  Bf X  Bf X  Bf S  ",
        "S  B3 B3 Bf X  X  X  X  X  Bf B3 B3 S  ",
        "S  S  S  Bf Bc Bf Tf Bf Bc Bf S  S  S  ",
        "Tf S  S  S  X  T3 X  T3 X  S  S  S  Tf ",
        "S  S  S  S  X  Bc X  Bc X  S  S  S  S  ",
        "S  S  S  S  X  Bf X  Bf X  S  S  S  S  ",
        "S  S  S  Bf X  X  Bc X  X  Bf S  S  S  ",
        "S  Bf S  Bf X  T3 T3 T3 X  Bf S  Bf S  ",
        "X  Bf Bc Bf X  B8 Bc B4 X  Bf Bc Bf X  ",
        "X  B3 X  X  X  Ba E  B5 X  X  X  B3 X  "
      ],
      bots: ["8*armor", "6*basic", "2*power", "4*fast"]
    };
  }
});

// ../battle-city/src/stages/stage-33.json
var require_stage_33 = __commonJS({
  "../battle-city/src/stages/stage-33.json"(exports, module) {
    module.exports = {
      name: "33",
      difficulty: 3,
      map: [
        "X  X  X  X  Tf X  X  X  X  Tf X  X  X  ",
        "X  Tf X  X  X  Tf X  X  Tf F  F  X  X  ",
        "X  X  Tf X  X  X  X  Tf F  Tc T5 X  X  ",
        "X  X  X  Tf X  F  F  F  F  F  X  Ta X  ",
        "X  T5 X  X  Tf F  F  Tf F  X  X  Tf X  ",
        "X  T3 T5 F  X  Tf F  F  Tf X  X  Ta X  ",
        "X  X  F  F  F  F  F  X  X  Tf X  X  X  ",
        "X  Tc T5 F  X  Tf F  X  X  X  Tf X  X  ",
        "X  F  F  F  Tf X  Tf X  Tc X  X  Tf X  ",
        "F  F  F  Tf X  X  X  X  Ta X  X  X  X  ",
        "X  X  Tf X  X  X  X  X  X  X  X  Ta Tf ",
        "X  X  X  X  X  B8 Bc B4 X  Tc T5 X  X  ",
        "T5 X  Tc X  X  Ba E  B5 X  X  X  X  X  "
      ],
      bots: ["4*fast", "8*armor", "4*power", "4*fast"]
    };
  }
});

// ../battle-city/src/stages/stage-34.json
var require_stage_34 = __commonJS({
  "../battle-city/src/stages/stage-34.json"(exports, module) {
    module.exports = {
      name: "34",
      difficulty: 4,
      map: [
        "X  X  X  X  B5 Ba X  X  X  X  X  X  X  ",
        "B5 B5 B5 Ba X  B5 X  X  B5 B5 X  X  X  ",
        "B5 B5 B5 Bf Bf X  X  X  B5 Bf B5 X  X  ",
        "Ba Ba X  Bf B5 X  X  Ba B5 Bf Bf X  X  ",
        "X  B5 X  Bf Ba B5 X  B5 Bf Bf Bf X  X  ",
        "X  B5 Ba X  X  Bf B5 Bf Ba Ba Bf X  X  ",
        "X  B5 X  X  Ba Bf Bf B5 X  B5 Bf X  X  ",
        "X  Ba X  X  B5 Bf Bf B5 X  B5 Bf X  X  ",
        "X  Ba B3 B3 X  Bf Bf Bf X  B5 B5 B3 Bf ",
        "X  Ba X  X  Ba B5 Bf Ba B5 B5 B5 Ba Ba ",
        "X  X  B5 X  Bf Ba B5 Bf Bf X  X  Ba X  ",
        "X  X  B5 Ba B5 B8 Bc B4 Bf B5 X  B5 X  ",
        "X  X  B5 Ba X  Ba E  B5 X  Bf Bf X  X  "
      ],
      bots: ["4*power", "10*fast", "6*armor"]
    };
  }
});

// ../battle-city/src/stages/stage-35.json
var require_stage_35 = __commonJS({
  "../battle-city/src/stages/stage-35.json"(exports, module) {
    module.exports = {
      name: "35",
      difficulty: 2,
      map: [
        "X  X  X  X  X  X  X  X  X  X  X  X  X  ",
        "X  X  X  X  Bf X  Bf X  X  X  X  X  X  ",
        "F  X  X  F  Bf F  Bf F  X  X  F  X  X  ",
        "Bf F  F  Bf Bf Bf Bf Bf F  F  Bf F  X  ",
        "Bf Bf Bf Bf Tf Bf Tf Bf Bf Bf Bf F  X  ",
        "R  R  R  Bf Bf Bf Bf Bf R  R  R  F  X  ",
        "R  Bf Bf Bf Bf Bf Bf Bf Bf Bf R  R  F  ",
        "Bf Bf Bf R  Bf Bf Bf R  Bf Bf Bf F  F  ",
        "Bf Bf R  R  R  Bf R  R  R  Bf Bf R  R  ",
        "F  R  R  F  F  F  F  F  R  R  F  R  F  ",
        "X  F  F  X  X  X  X  X  F  F  X  F  X  ",
        "X  X  X  X  X  B8 Bc B4 X  X  X  X  X  ",
        "X  X  X  X  X  Ba E  B5 X  X  X  X  X  "
      ],
      bots: ["4*power", "6*fast", "10*armor"]
    };
  }
});

// ../battle-city/src/stages/stage-4.json
var require_stage_4 = __commonJS({
  "../battle-city/src/stages/stage-4.json"(exports, module) {
    module.exports = {
      name: "4",
      difficulty: 1,
      map: [
        "X  F  F  X  X  X  X  X  X  X  X  F  X  ",
        "F  F  X  X  Bc Bf Bf Bc Bc X  X  X  F  ",
        "F  X  X  Ba Bf Bf Bf Bf Bf Bf Bc X  T3 ",
        "T3 X  X  Bf Bf Bf Bf Bf Bf Bf Bf B5 X  ",
        "X  X  Ba B3 X  X  X  B3 Bf Bf X  B5 X  ",
        "R  X  Ba X  T5 X  T5 X  Bf B5 X  X  X  ",
        "X  X  Bf X  Bc Bc X  X  Bf B5 X  R  R  ",
        "X  X  Bf Bf Bf Bf Bf Bf Bf Bf X  X  X  ",
        "X  Ba Bf Bf Bf Bf Bf Bf Bf Bf B5 X  X  ",
        "X  B3 B3 Bf Bf Bf Bf Bf Bf B3 B3 X  X  ",
        "X  Bf Bf Bc B3 Bf Bf B3 Bc Bf Bf X  F  ",
        "F  X  B3 B3 X  B8 Bc B4 B3 B3 X  F  F  ",
        "Tf F  X  X  X  Ba E  B5 X  X  F  F  Tf "
      ],
      bots: ["10*power", "5*fast", "2*basic", "3*armor"]
    };
  }
});

// ../battle-city/src/stages/stage-5.json
var require_stage_5 = __commonJS({
  "../battle-city/src/stages/stage-5.json"(exports, module) {
    module.exports = {
      name: "5",
      difficulty: 1,
      map: [
        "X  X  X  X  Bf Bf X  X  X  X  X  X  X  ",
        "Tc X  Bc X  Bf X  X  X  T3 T3 Tf X  X  ",
        "Tf X  Bf X  X  X  Bf X  X  X  X  X  X  ",
        "Bf X  Bf Bf Bf X  Bf Bf X  R  R  X  R  ",
        "B3 X  X  X  B3 X  X  X  X  R  X  X  X  ",
        "X  X  Bc X  R  R  X  R  R  R  X  Bf Bf ",
        "Bf Bf X  X  R  Bf X  Bf Bf X  X  X  X  ",
        "X  X  X  X  R  X  X  X  X  X  Ta T5 X  ",
        "R  R  R  X  R  X  Tf X  Bf X  Ta X  X  ",
        "X  X  X  Bc Bc X  X  X  X  X  Ta Bf Bf ",
        "X  X  X  X  Bf B3 B3 B3 Bf Bc X  X  X  ",
        "Bf Bf B3 X  X  B8 Bc B4 X  B3 Bf X  X  ",
        "B3 X  X  X  X  Ba E  B5 X  X  X  X  X  "
      ],
      bots: ["5*power", "2*armor", "8*basic", "5*fast"]
    };
  }
});

// ../battle-city/src/stages/stage-6.json
var require_stage_6 = __commonJS({
  "../battle-city/src/stages/stage-6.json"(exports, module) {
    module.exports = {
      name: "6",
      difficulty: 1,
      map: [
        "X  X  X  X  X  Ba X  B5 F  F  X  X  X  ",
        "X  B5 Ta X  B5 X  X  X  Ba F  B5 Ba F  ",
        "X  B5 Ta X  B5 X  Bf X  Ba F  B5 Ba F  ",
        "X  Bf X  X  Bf X  Tf X  Bf F  X  Bf F  ",
        "X  X  X  Ba T3 X  Bf X  B3 T5 X  F  F  ",
        "Bf Bf B5 X  X  F  Bf F  X  X  Ba Bf Bf ",
        "X  X  X  X  Ba F  F  F  B5 X  X  X  X  ",
        "Tf Bf Bf X  B3 F  F  F  B3 Ba Bf Bf Tf ",
        "T3 T3 T3 X  Bc X  F  X  Bc X  T3 T3 T3 ",
        "X  Bf X  X  Bf X  X  X  Bf X  X  X  X  ",
        "X  Bf B5 X  X  B3 X  B3 X  X  Ba Bf F  ",
        "X  X  B3 X  X  B8 Bc B4 X  X  F  F  F  ",
        "X  X  Bc X  X  Ba E  B5 X  X  Bc F  F  "
      ],
      bots: ["7*power", "2*fast", "9*basic", "2*armor"]
    };
  }
});

// ../battle-city/src/stages/stage-7.json
var require_stage_7 = __commonJS({
  "../battle-city/src/stages/stage-7.json"(exports, module) {
    module.exports = {
      name: "7",
      difficulty: 2,
      map: [
        "X  X  X  X  X  X  X  T3 T3 X  X  X  X  ",
        "X  X  Tf T3 T3 T3 X  X  X  X  Tf X  X  ",
        "X  X  Tf X  X  X  F  X  T3 Tf Tf X  X  ",
        "X  Tf X  X  X  F  Tf X  X  X  Tf X  X  ",
        "X  X  X  X  F  Tf Tf X  X  X  T3 Tf X  ",
        "X  Tf X  F  Tf Tf Tf X  Tf X  X  X  X  ",
        "X  Ta X  Tf Tf X  X  X  Tf Tf X  X  X  ",
        "T5 X  X  X  Tf X  Tf Tf Tf X  X  Ta X  ",
        "X  Ta Tf X  X  X  Tf Tf F  X  X  Tf X  ",
        "X  Tf X  X  X  X  Tf F  X  X  Tf Tf X  ",
        "X  T3 T3 Tf X  X  F  X  X  Tf X  X  X  ",
        "X  X  X  X  X  B8 Bc B4 X  T3 X  Tc Tf ",
        "Tc Tc X  X  X  Ba E  B5 X  X  X  X  X  "
      ],
      bots: ["3*basic", "4*fast", "6*power", "7*basic"]
    };
  }
});

// ../battle-city/src/stages/stage-8.json
var require_stage_8 = __commonJS({
  "../battle-city/src/stages/stage-8.json"(exports, module) {
    module.exports = {
      name: "8",
      difficulty: 3,
      map: [
        "X  X  Bf X  X  Bf X  Bc X  Bf X  X  X  ",
        "F  Bf Bf Bf X  Bf X  Tc X  Bf B5 X  X  ",
        "F  F  F  X  X  B3 X  Bf X  B3 X  Ba B5 ",
        "F  R  R  R  R  R  R  R  R  R  R  X  R  ",
        "X  Bf X  X  X  X  Bc Bc X  X  X  X  X  ",
        "X  X  Bf X  X  Ba Bf Bf B3 Bf B3 T3 T3 ",
        "Bf Bf X  Bf X  Ba Bf Bf F  Bf Tc Tc Bf ",
        "X  X  X  Tf X  Tc X  F  F  F  F  X  X  ",
        "R  R  X  R  R  R  R  R  X  R  R  R  R  ",
        "F  F  X  Ba X  X  Bc Bc X  X  X  X  X  ",
        "F  F  Bf X  B5 X  X  Ba X  Tc Bc Bf X  ",
        "F  Tc Bf X  B5 B8 Bc B4 X  B3 X  Bf X  ",
        "X  X  X  X  X  Ba E  B5 X  Bc X  B3 X  "
      ],
      bots: ["7*power", "2*armor", "4*fast", "7*basic"]
    };
  }
});

// ../battle-city/src/stages/stage-9.json
var require_stage_9 = __commonJS({
  "../battle-city/src/stages/stage-9.json"(exports, module) {
    module.exports = {
      name: "9",
      difficulty: 1,
      map: [
        "X  X  X  Bf X  X  X  X  X  Tc F  X  X  ",
        "Bf X  X  X  X  X  Tc F  Ta Tf T5 X  Bf ",
        "X  X  X  Tc F  Ta Tf T5 X  T3 F  X  X  ",
        "X  X  Ta Tf T5 X  T3 F  X  X  X  X  X  ",
        "X  X  X  T3 F  X  X  X  X  X  X  X  X  ",
        "X  X  X  F  Tc F  X  F  Tc F  X  X  X  ",
        "Tf Bf X  Ta Tf T5 X  Ta Tf T5 X  Bf Tf ",
        "X  X  X  F  T3 F  X  F  T3 F  X  X  X  ",
        "X  X  X  X  Tc X  X  X  Tc X  X  X  X  ",
        "Bf X  X  Ta Tf T5 X  Ta Tf T5 X  X  Bf ",
        "Bf X  X  F  T3 F  X  F  T3 F  X  X  Bf ",
        "X  X  Bc X  X  B8 Bc B4 X  X  Bc X  X  ",
        "X  X  Bf Bf X  Ba E  B5 X  Bf Bf X  X  "
      ],
      bots: ["6*fast", "4*fast", "7*power", "3*armor"]
    };
  }
});

// ../results/2026-11-18-coordination-control/tools/team_search_pair.ts
import { appendFileSync } from "node:fs";

// ../battle-city/src/engine/Game.ts
var STEP_MS = 1e3 / 60;

// ../battle-city/src/engine/constants.ts
var frame = (n) => 1e3 / 60 * n;
var BLOCK_SIZE = 16;
var TANK_SIZE = BLOCK_SIZE;
var FIELD_BLOCK_SIZE = 13;
var FIELD_SIZE = BLOCK_SIZE * FIELD_BLOCK_SIZE;
var BULLET_SIZE = 3;
var STEEL_POWER = 3;
var SCREEN_WIDTH = 16 * BLOCK_SIZE;
var SCREEN_HEIGHT = 15 * BLOCK_SIZE;
var TANK_KILL_SCORE_MAP = {
  basic: 100,
  fast: 200,
  power: 300,
  armor: 400
};
var ITEM_SIZE_MAP = {
  BRICK: 4,
  STEEL: 8,
  RIVER: BLOCK_SIZE,
  SNOW: BLOCK_SIZE,
  FOREST: BLOCK_SIZE
};
var N_MAP = {
  BRICK: FIELD_SIZE / ITEM_SIZE_MAP.BRICK,
  // 52
  STEEL: FIELD_SIZE / ITEM_SIZE_MAP.STEEL,
  // 26
  RIVER: FIELD_SIZE / ITEM_SIZE_MAP.RIVER,
  // 13
  SNOW: FIELD_SIZE / ITEM_SIZE_MAP.SNOW,
  // 13
  FOREST: FIELD_SIZE / ITEM_SIZE_MAP.FOREST
  // 13
};
var TANK_LEVELS = ["basic", "fast", "power", "armor"];
var PLAYER_SPAWN_POS = {
  player1: { x: 4 * BLOCK_SIZE, y: 12 * BLOCK_SIZE },
  player2: { x: 8 * BLOCK_SIZE, y: 12 * BLOCK_SIZE }
};
var LIFE_BONUS_SCORE = 1e4;
var BOT_SPAWN_X = [6 * BLOCK_SIZE, 12 * BLOCK_SIZE, 0];
var POWER_UP_BOT_INDICES = [3, 10, 17];
var MAX_BOT_ON_FIELD = { single: 4, multi: 6 };
function botSpawnInterval(stageNumber, multi) {
  return frame(190 - 4 * Math.min(stageNumber, 35) - (multi ? 20 : 0));
}
var BOT_FLICKER_DURATION = frame(56);
var SCORE_POPUP_DURATION = frame(48);
var POWER_UP_SCORE = 500;
var INITIAL_LIVES = 3;
var SPAWN_HELMET_DURATION = frame(135);
var AUTOPILOT_START = 2e3;
var AUTOPILOT_IDLE = 5e3;
var BLOCK_TIMEOUT = 200;
var BLOCK_DISTANCE_THRESHOLD = 0.01;
var STAR_ARMOR_SCORE = 5e3;
var TIMER_FREEZE_TICKS = 10;
var TIMER_FREEZE_TICK = frame(64);
var SNOW_SLIDE_START = 16;
var SNOW_SLIDE_LOCK = 8;
var HELMET_POWERUP_DURATION = frame(630);
var SHOVEL_STEEL_DURATION = frame(1076);
var SHOVEL_BLINK_INTERVAL = frame(16);
var SHOVEL_BLINK_TIMES = 6;

// ../battle-city/src/engine/entities/Tank.ts
var nextTankId = 1;
var Tank = class {
  tankId;
  side;
  level;
  color;
  x;
  y;
  direction;
  /** 是否在本帧发生平移（驱动履带动画） */
  moving = false;
  hp;
  alive = true;
  /** 转向预留坐标：沿当前移动轴吸附到 8 的倍数后的落点，供垂直转向时对齐使用 */
  rx;
  ry;
  /** 冰面剩余滑行量（px），只有玩家坦克使用；离开冰面时保留，回到冰面继续生效 */
  slide = 0;
  /** >0 表示被冻结（队友命中/timer），需等待若干 ms 才能再移动；转向不受影响 */
  frozenTimeout = 0;
  /** >0 表示开火冷却中 */
  cooldown = 0;
  /** >0 表示处于无敌头盔保护中（ms） */
  helmetDuration = 0;
  /** 是否可见（被队友击中冻结时闪烁） */
  visible = true;
  /** 该 bot 是否携带道具（被击中时掉落） */
  withPowerUp = false;
  /** 进入战场的场景时间（出生闪烁结束时），bot 变色动画以此为起点 */
  bornAt = 0;
  constructor(init) {
    this.tankId = nextTankId++;
    this.side = init.side;
    this.level = init.level ?? "basic";
    this.color = init.color ?? (init.side === "player" ? "yellow" : "silver");
    this.direction = init.direction ?? "up";
    this.x = init.x;
    this.y = init.y;
    this.rx = init.x;
    this.ry = init.y;
    this.hp = init.hp ?? 1;
    this.helmetDuration = init.helmetDuration ?? 0;
    this.withPowerUp = init.withPowerUp ?? false;
  }
  rect() {
    return { x: this.x, y: this.y, width: TANK_SIZE, height: TANK_SIZE };
  }
};
function resetTankIds() {
  nextTankId = 1;
}

// ../battle-city/src/engine/entities/Explosion.ts
var nextExplosionId = 1;
var SMALL_TIMELINE = [
  { shape: "s0", duration: frame(4) },
  { shape: "s1", duration: frame(3) },
  { shape: "s2", duration: frame(2) }
];
var BIG_TIMELINE = [
  { shape: "s0", duration: frame(7) },
  { shape: "s1", duration: frame(5) },
  { shape: "s2", duration: frame(7) },
  { shape: "b0", duration: frame(5) },
  { shape: "b1", duration: frame(7) },
  { shape: "s2", duration: frame(5) }
];
var BIG_EXPLOSION_DURATION = BIG_TIMELINE.reduce((sum, f) => sum + f.duration, 0);
var Explosion = class {
  id;
  cx;
  cy;
  kind;
  elapsed = 0;
  done = false;
  constructor(center, kind) {
    this.id = nextExplosionId++;
    this.cx = center.x;
    this.cy = center.y;
    this.kind = kind;
  }
  get timeline() {
    return this.kind === "big" ? BIG_TIMELINE : SMALL_TIMELINE;
  }
  /** 当前应显示的形状 */
  shape() {
    let acc = 0;
    for (const frame2 of this.timeline) {
      acc += frame2.duration;
      if (this.elapsed < acc) {
        return frame2.shape;
      }
    }
    return this.timeline[this.timeline.length - 1].shape;
  }
  advance(delta) {
    this.elapsed += delta;
    const total = this.timeline.reduce((sum, f) => sum + f.duration, 0);
    if (this.elapsed >= total) {
      this.done = true;
    }
  }
};

// ../battle-city/src/engine/entities/Flicker.ts
var TIMELINE = [
  { shape: 3, frames: 3 },
  { shape: 2, frames: 3 },
  { shape: 1, frames: 3 },
  { shape: 0, frames: 3 },
  { shape: 1, frames: 3 },
  { shape: 2, frames: 3 },
  { shape: 3, frames: 3 },
  { shape: 2, frames: 3 },
  { shape: 1, frames: 3 },
  { shape: 0, frames: 3 },
  { shape: 1, frames: 3 },
  { shape: 2, frames: 3 },
  { shape: 3, frames: 1 }
];
var FLICKER_DURATION = TIMELINE.reduce((sum, item) => sum + frame(item.frames), 0);
var nextFlickerId = 1;
var Flicker = class {
  id;
  tank;
  /** 播放速度倍率，bot 出生按 BOT_FLICKER_DURATION 换算 */
  speed;
  elapsed = 0;
  done = false;
  constructor(tank2, speed = 1) {
    this.id = nextFlickerId++;
    this.tank = tank2;
    this.speed = speed;
  }
  get x() {
    return this.tank.x;
  }
  get y() {
    return this.tank.y;
  }
  shape() {
    let acc = 0;
    for (const item of TIMELINE) {
      acc += frame(item.frames) / this.speed;
      if (this.elapsed < acc) {
        return item.shape;
      }
    }
    return TIMELINE[TIMELINE.length - 1].shape;
  }
  advance(delta) {
    this.elapsed += delta;
    if (this.elapsed >= FLICKER_DURATION / this.speed) {
      this.done = true;
    }
  }
  rect() {
    return { x: this.x, y: this.y, width: TANK_SIZE, height: TANK_SIZE };
  }
};

// ../battle-city/src/engine/entities/PowerUp.ts
var nextPowerUpId = 1;
var PowerUp = class {
  id;
  name;
  x;
  y;
  visible = true;
  /** 闪烁计时（每 8 帧切换可见性） */
  blinkTimer = 0;
  dead = false;
  constructor(name, x, y) {
    this.id = nextPowerUpId++;
    this.name = name;
    this.x = x;
    this.y = y;
  }
  /** 拾取碰撞框：居中 8×8 */
  rect() {
    return { x: this.x + BLOCK_SIZE / 4, y: this.y + BLOCK_SIZE / 4, width: 8, height: 8 };
  }
};

// ../battle-city/src/engine/entities/ScorePopup.ts
var nextScorePopupId = 1;
var ScorePopup = class {
  id;
  score;
  x;
  y;
  /** 击杀分数要等爆炸播完才出现（旧版 destroyTank 先 explosion 再 score） */
  delay;
  remaining = SCORE_POPUP_DURATION;
  done = false;
  constructor(score, x, y, delay = 0) {
    this.id = nextScorePopupId++;
    this.score = score;
    this.x = x;
    this.y = y;
    this.delay = delay;
  }
  get visible() {
    return this.delay <= 0;
  }
  advance(delta) {
    if (this.delay > 0) {
      this.delay -= delta;
      return;
    }
    this.remaining -= delta;
    if (this.remaining <= 0) {
      this.done = true;
    }
  }
};

// ../battle-city/src/engine/physics/geometry.ts
function between(min, value, max, threshold = 0) {
  return min - threshold <= value && value <= max + threshold;
}
function testCollide(a, b, threshold = 0) {
  return between(a.x - b.width, b.x, a.x + a.width, threshold) && between(a.y - b.height, b.y, a.y + a.height, threshold);
}
function isInField(rect) {
  return between(0, rect.x, FIELD_SIZE - rect.width) && between(0, rect.y, FIELD_SIZE - rect.height);
}
var round8 = (x) => Math.round(x / 8) * 8;
var floor8 = (x) => Math.floor(x / 8) * 8;
var ceil8 = (x) => Math.ceil(x / 8) * 8;
function isPerpendicular(d1, d2) {
  const v1 = d1 === "up" || d1 === "down";
  const v2 = d2 === "up" || d2 === "down";
  return v1 !== v2;
}
function getDirectionInfo(direction) {
  switch (direction) {
    case "up":
      return { axis: "y", delta: -1 };
    case "down":
      return { axis: "y", delta: 1 };
    case "left":
      return { axis: "x", delta: -1 };
    case "right":
      return { axis: "x", delta: 1 };
  }
}

// ../battle-city/src/engine/values.ts
function moveSpeed(tank2) {
  if (tank2.side === "player") {
    return 0.045;
  }
  return tank2.level === "fast" ? 0.06 : 0.03;
}
function bulletSpeed(tank2) {
  if (tank2.side === "player") {
    return tank2.level === "basic" ? 0.12 : 0.18;
  }
  if (tank2.level === "basic") {
    return 0.12;
  } else if (tank2.level === "power") {
    return 0.24;
  } else {
    return 0.18;
  }
}
function bulletPower(tank2) {
  if (tank2.side === "player" && tank2.level === "armor") {
    return 3;
  } else if (tank2.side === "bot" && tank2.level === "power") {
    return 2;
  } else {
    return 1;
  }
}
function bulletInterval(tank2) {
  return tank2.level === "basic" ? 300 : 200;
}
function bulletLimit(tank2) {
  if (tank2.side === "bot" || tank2.level === "basic" || tank2.level === "fast") {
    return 1;
  } else {
    return 2;
  }
}

// ../battle-city/src/engine/ai/lane.ts
var FRIENDLY_MARGIN = 2;
var BULLET_OFFSET = 6;
var BULLET_WIDTH = 3;
var EPS = 0.01;
function laneRect(pos, direction, from, to, margin) {
  const across = BULLET_OFFSET - margin;
  const width = BULLET_WIDTH + 2 * margin;
  const length = to - from - 2 * EPS;
  switch (direction) {
    case "up":
      return { x: pos.x + across, y: pos.y - to + EPS, width, height: length };
    case "down":
      return { x: pos.x + across, y: pos.y + TANK_SIZE + from + EPS, width, height: length };
    case "left":
      return { x: pos.x - to + EPS, y: pos.y + across, width: length, height: width };
    case "right":
      return { x: pos.x + TANK_SIZE + from + EPS, y: pos.y + across, width: length, height: width };
  }
}
function distanceTo(pos, direction, rect) {
  switch (direction) {
    case "up":
      return pos.y - (rect.y + rect.height);
    case "down":
      return rect.y - (pos.y + TANK_SIZE);
    case "left":
      return pos.x - (rect.x + rect.width);
    case "right":
      return rect.x - (pos.x + TANK_SIZE);
  }
}
function edgeDistance(pos, direction) {
  switch (direction) {
    case "up":
      return pos.y;
    case "down":
      return FIELD_SIZE - pos.y - TANK_SIZE;
    case "left":
      return pos.x;
    case "right":
      return FIELD_SIZE - pos.x - TANK_SIZE;
  }
}
function eagleGuard(map) {
  if (map.eagle == null) {
    return null;
  }
  const ring = BLOCK_SIZE / 2;
  return {
    x: map.eagle.x - ring,
    y: map.eagle.y - ring,
    width: BLOCK_SIZE + 2 * ring,
    height: BLOCK_SIZE + 2 * ring
  };
}
function brickInFront(map, pos, direction) {
  const rect = laneRect(pos, direction, 0, ITEM_SIZE_MAP.BRICK, 0);
  if (map.brickIndicesIn(rect).length === 0) {
    return false;
  }
  const guard = eagleGuard(map);
  return guard == null || !testCollide(guard, rect, -EPS);
}
function openLane(map, pos, direction, max) {
  const limit = Math.min(max, edgeDistance(pos, direction));
  let to = 0;
  while (to < limit) {
    const next = Math.min(to + ITEM_SIZE_MAP.BRICK, limit);
    const rect = laneRect(pos, direction, to, next, 0);
    if (map.steelIndicesIn(rect).length > 0 || map.brickIndicesIn(rect).length > 0) break;
    to = next;
  }
  return to > 0 ? laneRect(pos, direction, 0, to, 0) : null;
}
function shouldDig(map, tank2) {
  const { axis, delta } = getDirectionInfo(tank2.direction);
  const rect = tank2.rect();
  rect[axis] += delta;
  return map.collideBrick(rect, -EPS) && brickInFront(map, tank2, tank2.direction);
}
function scanLane(map, tanks, self, pos, direction) {
  let hit = { kind: "edge", distance: edgeDistance(pos, direction) };
  const consider = (kind, rect, margin) => {
    const lane = laneRect(pos, direction, 0, hit.distance, margin);
    if (hit.distance > 0 && testCollide(lane, rect, -EPS)) {
      const distance = Math.max(0, distanceTo(pos, direction, rect));
      if (distance < hit.distance) {
        hit = { kind, distance };
      }
    }
  };
  for (const tank2 of tanks) {
    if (tank2 !== self && tank2.alive) {
      const friendly = tank2.side === "player";
      consider(friendly ? "player" : "bot", tank2.rect(), friendly ? FRIENDLY_MARGIN : 0);
    }
  }
  if (map.eagle != null) {
    const eagle = { x: map.eagle.x, y: map.eagle.y, width: BLOCK_SIZE, height: BLOCK_SIZE };
    consider("eagle", eagle, FRIENDLY_MARGIN);
  }
  const guard = eagleGuard(map);
  const layer = ITEM_SIZE_MAP.BRICK;
  let bricks = 0;
  for (let from = 0; from < hit.distance; from += layer) {
    const rect = laneRect(pos, direction, from, Math.min(from + layer, hit.distance), 0);
    if (map.steelIndicesIn(rect).length > 0) {
      return { hit: { kind: "steel", distance: from }, bricks };
    }
    if (map.brickIndicesIn(rect).length > 0) {
      if (guard != null && testCollide(guard, rect, -EPS)) {
        return { hit: { kind: "eagle", distance: from }, bricks };
      }
      bricks += 1;
    }
  }
  return { hit, bricks };
}

// ../battle-city/src/engine/ai/spots.ts
var N = 26;
var getRow = (t) => Math.floor(t / N);
var getCol = (t) => t % N;
var left = (t) => getCol(t) === 0 ? null : t - 1;
var right = (t) => getCol(t) === N - 1 ? null : t + 1;
var up = (t) => getRow(t) === 0 ? null : t - N;
var down = (t) => getRow(t) === N - 1 ? null : t + N;
var dirs = [left, right, up, down];
function around(t) {
  return [
    up(t),
    left(t) != null ? up(left(t)) : null,
    left(t),
    left(t) != null ? down(left(t)) : null,
    down(t),
    right(t) != null ? down(right(t)) : null,
    right(t),
    up(t) != null ? right(up(t)) : null
  ].filter((x) => x != null);
}
function getTankSpot(point) {
  const col = Math.round((point.x + 8) / 8);
  const row = Math.round((point.y + 8) / 8);
  return row * N + col;
}
function spotToTankPos(t) {
  return { x: getCol(t) * 8 - 8, y: getRow(t) * 8 - 8 };
}
var PASS_THRESHOLD = -0.01;
function buildSpots(map) {
  const spots = new Array(N * N);
  for (let row = 0; row < N; row += 1) {
    for (let col = 0; col < N; col += 1) {
      const t = row * N + col;
      if (row === 0 || col === 0) {
        spots[t] = { t, canPass: false };
        continue;
      }
      const rect = { x: col * 8 - 8, y: row * 8 - 8, width: 16, height: 16 };
      const blocked = map.collideBrick(rect, PASS_THRESHOLD) || map.collideSteel(rect, PASS_THRESHOLD) || map.collideRiver(rect, PASS_THRESHOLD);
      spots[t] = { t, canPass: !blocked };
    }
  }
  return spots;
}

// ../battle-city/src/engine/ai/dig-path.ts
var BRICK_LAYER_COST = 2;
var EPS2 = 0.01;
function tankRect(t) {
  return { ...spotToTankPos(t), width: BLOCK_SIZE, height: BLOCK_SIZE };
}
function shrink(rect) {
  return {
    x: rect.x + EPS2,
    y: rect.y + EPS2,
    width: rect.width - 2 * EPS2,
    height: rect.height - 2 * EPS2
  };
}
function diggable(map, t) {
  if (getRow(t) === 0 || getCol(t) === 0) return false;
  const rect = shrink(tankRect(t));
  if (map.steelIndicesIn(rect).length > 0 || map.collideRiver(rect, -EPS2)) return false;
  if (map.eagle != null) {
    const eagle = { ...map.eagle, width: BLOCK_SIZE, height: BLOCK_SIZE };
    if (testCollide(eagle, rect, -EPS2)) return false;
  }
  return true;
}
function hasBricks(map, t) {
  return map.brickIndicesIn(shrink(tankRect(t))).length > 0;
}
function layersToDig(map, guard, u, v) {
  const p2 = spotToTankPos(u);
  const depth = ITEM_SIZE_MAP.BRICK;
  let count = 0;
  for (let i = 0; i < 2; i += 1) {
    let layer;
    let band;
    if (v === u - N || v === u + N) {
      const y = v === u - N ? p2.y - 8 + i * depth : p2.y + 16 + i * depth;
      layer = { x: p2.x, y, width: BLOCK_SIZE, height: depth };
      band = { x: p2.x + BULLET_OFFSET, y, width: BULLET_WIDTH, height: depth };
    } else {
      const x = v === u - 1 ? p2.x - 8 + i * depth : p2.x + 16 + i * depth;
      layer = { x, y: p2.y, width: depth, height: BLOCK_SIZE };
      band = { x, y: p2.y + BULLET_OFFSET, width: depth, height: BULLET_WIDTH };
    }
    if (map.brickIndicesIn(shrink(layer)).length === 0) continue;
    if (guard != null && testCollide(guard, layer, -EPS2)) return Infinity;
    if (map.brickIndicesIn(shrink(band)).length === 0) return Infinity;
    count += 1;
  }
  return count;
}
function digDistances(map, start, { layerCost = BRICK_LAYER_COST, avoid, extraCost } = {}) {
  const dist = new Float64Array(N * N).fill(Infinity);
  const prev = new Int32Array(N * N).fill(-1);
  const passable = new Int8Array(N * N).fill(-1);
  const canStand = (t) => {
    if (passable[t] === -1) passable[t] = diggable(map, t) && !avoid?.(t) ? 1 : 0;
    return passable[t] === 1;
  };
  const guard = eagleGuard(map);
  const heap = new MinHeap();
  dist[start] = 0;
  heap.push(start, 0);
  while (heap.size > 0) {
    const [u, d] = heap.pop();
    if (d > dist[u]) continue;
    for (const dir of dirs) {
      const v = dir(u);
      if (v == null || !canStand(v)) continue;
      const layers = layersToDig(map, guard, u, v);
      const cost = d + 1 + (layers === 0 ? 0 : layerCost * layers) + (extraCost?.(v) ?? 0);
      if (cost < dist[v]) {
        dist[v] = cost;
        prev[v] = u;
        heap.push(v, cost);
      }
    }
  }
  return { dist, prev };
}
function digPath(graph, end) {
  if (graph.dist[end] === Infinity) return null;
  const path = [end];
  while (graph.prev[path[0]] !== -1) {
    path.unshift(graph.prev[path[0]]);
  }
  return path;
}
var MinHeap = class {
  items = [];
  get size() {
    return this.items.length;
  }
  push(value, priority) {
    const items = this.items;
    items.push([value, priority]);
    let i = items.length - 1;
    while (i > 0) {
      const parent = i - 1 >> 1;
      if (items[parent][1] <= items[i][1]) break;
      [items[parent], items[i]] = [items[i], items[parent]];
      i = parent;
    }
  }
  pop() {
    const items = this.items;
    const top = items[0];
    const last = items.pop();
    if (items.length > 0) {
      items[0] = last;
      let i = 0;
      while (true) {
        const l = 2 * i + 1;
        const r = l + 1;
        let min = i;
        if (l < items.length && items[l][1] < items[min][1]) min = l;
        if (r < items.length && items[r][1] < items[min][1]) min = r;
        if (min === i) break;
        [items[min], items[i]] = [items[i], items[min]];
        i = min;
      }
    }
    return top;
  }
};

// ../battle-city/src/engine/ai/env.ts
var RelativePosition = class {
  dx;
  dy;
  absdx;
  absdy;
  constructor(subject, object) {
    this.dx = object.x - subject.x;
    this.dy = object.y - subject.y;
    this.absdx = Math.abs(this.dx);
    this.absdy = Math.abs(this.dy);
  }
  getPrimaryDirection() {
    if (this.absdx > this.absdy) {
      return this.dx > 0 ? "right" : "left";
    }
    return this.dy > 0 ? "down" : "up";
  }
  /** 沿某方向到达目标的前进距离 length 与垂直偏移 offset */
  getForwardInfo(direction) {
    switch (direction) {
      case "left":
        return { length: -this.dx, offset: this.absdy };
      case "right":
        return { length: this.dx, offset: this.absdy };
      case "up":
        return { length: -this.dy, offset: this.absdx };
      case "down":
        return { length: this.dy, offset: this.absdx };
    }
  }
};
var FireThreshold = {
  eagle(len) {
    if (len < 0) return 0.1;
    if (len <= 6 * BLOCK_SIZE) return 0.6;
    return 0;
  },
  playerTank(len) {
    if (len < 0) return 0.1;
    if (len <= 6 * BLOCK_SIZE) return 0.5;
    return 0;
  },
  destroyable(len) {
    return 0.6 - len / 300;
  },
  idle() {
    return 0.05;
  }
};
function movedTankRect(tank2, axis, amount) {
  const shrink2 = 0.16;
  const base = {
    x: tank2.x + shrink2,
    y: tank2.y + shrink2,
    width: TANK_SIZE - 2 * shrink2,
    height: TANK_SIZE - 2 * shrink2
  };
  if (axis === "x") base.x += amount;
  else base.y += amount;
  return base;
}
function aheadLength(tank2, direction, size, hasCell) {
  const { axis, delta } = getDirectionInfo(direction);
  for (let step2 = 1; step2 < 64; step2 += 1) {
    const rect = movedTankRect(tank2, axis, delta * step2 * size);
    if (rect.x + rect.width <= 0 || rect.x >= FIELD_SIZE || rect.y + rect.height <= 0 || rect.y >= FIELD_SIZE) {
      return Infinity;
    }
    if (hasCell(rect)) {
      return (step2 - 1) * size;
    }
  }
  return Infinity;
}
function lookAhead(map, tank2, direction) {
  const brickLen = aheadLength(
    tank2,
    direction,
    ITEM_SIZE_MAP.BRICK,
    (r) => map.brickIndicesIn(r).length > 0
  );
  const steelLen = aheadLength(
    tank2,
    direction,
    ITEM_SIZE_MAP.STEEL,
    (r) => map.steelIndicesIn(r).length > 0
  );
  const riverLen = aheadLength(
    tank2,
    direction,
    ITEM_SIZE_MAP.RIVER,
    (r) => map.collideRiver(r, -0.02)
  );
  if (brickLen === Infinity && steelLen === Infinity && riverLen === Infinity) {
    let border;
    if (direction === "up") border = tank2.y;
    else if (direction === "down") border = FIELD_SIZE - tank2.y - TANK_SIZE;
    else if (direction === "left") border = tank2.x;
    else border = FIELD_SIZE - tank2.x - TANK_SIZE;
    return { type: "border", length: border };
  } else if (steelLen <= brickLen && steelLen <= riverLen) {
    return { type: "steel", length: steelLen };
  } else if (riverLen <= brickLen) {
    return { type: "river", length: riverLen };
  } else {
    return { type: "brick", length: brickLen };
  }
}
function getEnv(map, tanks, tank2) {
  const eagle = map.eagle != null ? new RelativePosition(tank2, map.eagle) : null;
  let nearest2 = null;
  let minDist = Infinity;
  for (const t of tanks) {
    if (t.side === "player" && t.alive) {
      const d = Math.abs(t.x - tank2.x) + Math.abs(t.y - tank2.y);
      if (d < minDist) {
        minDist = d;
        nearest2 = t;
      }
    }
  }
  const nearestPlayer = nearest2 != null ? new RelativePosition(tank2, nearest2) : null;
  return {
    eagle,
    nearestPlayer,
    barrier: {
      up: lookAhead(map, tank2, "up"),
      down: lookAhead(map, tank2, "down"),
      left: lookAhead(map, tank2, "left"),
      right: lookAhead(map, tank2, "right")
    }
  };
}
function determineFire(tank2, env2, rand) {
  const random = rand();
  const ahead = env2.barrier[tank2.direction];
  if (ahead.type === "brick" && random < FireThreshold.destroyable(ahead.length)) {
    return true;
  }
  if (env2.eagle != null) {
    const info = env2.eagle.getForwardInfo(tank2.direction);
    if (info.offset <= 8 && random < FireThreshold.eagle(info.length)) {
      return true;
    }
  }
  if (env2.nearestPlayer != null) {
    const info = env2.nearestPlayer.getForwardInfo(tank2.direction);
    if (info.offset <= 8 && random < FireThreshold.playerTank(info.length)) {
      return true;
    }
  }
  return random < FireThreshold.idle();
}

// ../battle-city/src/engine/ai/fire-estimate.ts
function getAIFireCount(est) {
  return est.brickCount <= 3 ? 1 : 2;
}
function getFireResist(est) {
  return est.brickCount + est.steelCount * 100;
}
var e = 0.1;
function anySteel(map, r) {
  return map.steelIndicesIn(r).length > 0;
}
function anyBrick(map, r) {
  return map.brickIndicesIn(r).length > 0;
}
function getIdealFireEstMap(map, t) {
  const estMap = /* @__PURE__ */ new Map();
  estMap.set(t, { target: t, source: t, distance: 0, brickCount: 0, steelCount: 0 });
  for (const dir of [left, right, up, down]) {
    let lastPos = t;
    let cntPos = dir(lastPos);
    let brickCount = 0;
    let steelCount = 0;
    let distance = 8;
    while (cntPos != null) {
      const start = { x: getCol(lastPos) * 8, y: getRow(lastPos) * 8 };
      const end = { x: getCol(cntPos) * 8, y: getRow(cntPos) * 8 };
      let r1;
      let r2;
      if (dir === left) {
        r1 = { x: end.x + 4 + e, y: end.y - e, width: 4 - 2 * e, height: 2 * e };
        r2 = { x: end.x + e, y: end.y - e, width: 4 - 2 * e, height: 2 * e };
      } else if (dir === right) {
        r1 = { x: start.x + e, y: start.y - e, width: 4 - 2 * e, height: 2 * e };
        r2 = { x: start.x + e + 4, y: start.y - e, width: 4 - 2 * e, height: 2 * e };
      } else if (dir === up) {
        r1 = { x: end.x - e, y: end.y + e + 4, width: 2 * e, height: 4 - 2 * e };
        r2 = { x: end.x - e, y: end.y + e, width: 2 * e, height: 4 - 2 * e };
      } else {
        r1 = { x: start.x - e, y: start.y + e, width: 2 * e, height: 4 - 2 * e };
        r2 = { x: start.x - e, y: start.y + e + 4, width: 2 * e, height: 4 - 2 * e };
      }
      const collidedWithSteel = anySteel(map, r1) || anySteel(map, r2);
      if (collidedWithSteel) {
        steelCount += 1;
      } else {
        if (anyBrick(map, r1)) brickCount += 1;
        if (anyBrick(map, r2)) brickCount += 1;
      }
      estMap.set(cntPos, { source: cntPos, distance, target: t, brickCount, steelCount });
      lastPos = cntPos;
      cntPos = dir(cntPos);
      distance += 8;
    }
  }
  return estMap;
}
function mergeEstMap(a, b) {
  for (const [key, value] of b.entries()) {
    const cur = a.get(key);
    if (cur == null || getFireResist(cur) < getFireResist(value)) {
      a.set(key, value);
    }
  }
  return a;
}
function calculateFireEstimateMap(weakSpots, map) {
  return weakSpots.map((s) => getIdealFireEstMap(map, s)).reduce((acc, m) => mergeEstMap(acc, m), /* @__PURE__ */ new Map());
}

// ../battle-city/src/engine/ai/path-follower.ts
var REACH_EPS = 0.01;
var PathFollower = class {
  path = [];
  pathIndex = 0;
  turning = false;
  segDir = "down";
  segAxis = "y";
  segSign = 1;
  segTarget = 0;
  /** 路径已走完 */
  done = true;
  blockAcc = 0;
  lastX = 0;
  lastY = 0;
  /** 已朝向本段方向、还没走到头时返回这个方向：这时前方挡路的东西就在路线上 */
  advancing(tank2) {
    if (this.done || this.turning || tank2.direction !== this.segDir) {
      return null;
    }
    const ahead = (this.segTarget - tank2[this.segAxis]) * this.segSign;
    return ahead > REACH_EPS ? this.segDir : null;
  }
  /** 本段要走的方向，可能还没转过去；路径走完为 null */
  heading() {
    return this.done ? null : this.segDir;
  }
  /** path 为 null 或少于 2 个点时返回 false，由调用方决定等待还是换目标 */
  begin(tank2, path) {
    if (path == null || path.length < 2) {
      return false;
    }
    this.path = path;
    this.pathIndex = Math.max(0, path.indexOf(getTankSpot(tank2)));
    this.blockAcc = 0;
    this.lastX = tank2.x;
    this.lastY = tank2.y;
    this.nextSegment(tank2);
    return true;
  }
  /** 本 tick 的移动意图；连续 BLOCK_TIMEOUT 没有位移（冻结除外）返回 blocked */
  step(tank2, delta) {
    if (this.detectBlocked(tank2, delta)) {
      return { move: null, status: "blocked" };
    }
    if (this.turning || tank2.direction !== this.segDir) {
      this.turning = false;
      return { move: { type: "turn", direction: this.segDir }, status: "moving" };
    }
    const ahead = (this.segTarget - tank2[this.segAxis]) * this.segSign;
    if (ahead <= REACH_EPS) {
      this.nextSegment(tank2);
      return { move: null, status: this.done ? "arrived" : "moving" };
    }
    return { move: { type: "forward", maxDistance: ahead }, status: "moving" };
  }
  nextSegment(tank2) {
    if (this.pathIndex >= this.path.length - 1) {
      this.done = true;
      return;
    }
    const deltaStep = this.path[this.pathIndex + 1] - this.path[this.pathIndex];
    let step2 = 1;
    while (this.pathIndex + step2 + 1 < this.path.length && this.path[this.pathIndex + step2 + 1] - this.path[this.pathIndex + step2] === deltaStep) {
      step2 += 1;
    }
    this.pathIndex += step2;
    const targetPos = spotToTankPos(this.path[this.pathIndex]);
    this.segDir = new RelativePosition(tank2, targetPos).getPrimaryDirection();
    const { axis, delta } = getDirectionInfo(this.segDir);
    this.segAxis = axis;
    this.segSign = delta;
    this.segTarget = targetPos[axis];
    this.turning = true;
    this.done = false;
  }
  detectBlocked(tank2, delta) {
    let blocked = false;
    if (tank2.frozenTimeout > 0) {
      this.blockAcc = 0;
    } else {
      const moved = Math.abs(tank2.x - this.lastX) + Math.abs(tank2.y - this.lastY);
      this.blockAcc = moved <= BLOCK_DISTANCE_THRESHOLD ? this.blockAcc + delta : 0;
      if (this.blockAcc >= BLOCK_TIMEOUT) {
        this.blockAcc = 0;
        blocked = true;
      }
    }
    this.lastX = tank2.x;
    this.lastY = tank2.y;
    return blocked;
  }
};

// ../battle-city/src/engine/ai/pathfinding.ts
function findPath(spots, start, target, calculateScore = (step2) => step2) {
  const stop = typeof target === "number" ? (s) => s.t === target : target;
  const pre = new Array(spots.length).fill(-1);
  const distance = new Array(spots.length).fill(Infinity);
  let end = -1;
  let minScore = Infinity;
  let step2 = 0;
  let frontier = /* @__PURE__ */ new Set([start]);
  while (frontier.size > 0) {
    step2 += 1;
    const next = /* @__PURE__ */ new Set();
    for (const u of frontier) {
      const spot = spots[u];
      if (!spot.canPass) {
        continue;
      }
      distance[u] = step2;
      if (stop(spot)) {
        const score = calculateScore(step2, spot);
        if (score < minScore) {
          minScore = score;
          end = u;
        }
      }
      for (const dir of dirs) {
        const v = dir(u);
        if (v != null && distance[v] === Infinity) {
          next.add(v);
          pre[v] = u;
        }
      }
    }
    frontier = next;
  }
  if (end === -1) {
    return null;
  }
  const path = [];
  let cur = end;
  while (true) {
    path.unshift(cur);
    if (cur === start) {
      break;
    }
    cur = pre[cur];
  }
  return path;
}

// ../battle-city/src/engine/ai/bot-brain.ts
var DIG_LAYER_COST = 6;
var ATTACK_CHANCE = 0.2;
var ATTACK_RAMP = 6e4;
var AIM_RANGE = 6 * BLOCK_SIZE;
var AIM_CHANCE = 0.05;
var AIM_RAMP = 6e4;
var AIM_HOLD = 300;
var BASE_HIT_PENALTY = 3e3;
var DIRECTIONS = ["up", "down", "left", "right"];
function rampedChance(max, ramp, time) {
  return max * Math.min(1, time / ramp);
}
function randomPassableSpot(spots, random) {
  for (let i = 0; i < 1e3; i += 1) {
    const t = Math.floor(random() * spots.length);
    if (spots[t].canPass) {
      return t;
    }
  }
  return spots.findIndex((s) => s.canPass);
}
var BotBrain = class {
  phase = "planning";
  follower = new PathFollower();
  goalIsEagle = false;
  /** 当前路线要打砖 */
  digRoute = false;
  digging = false;
  fireTimer = 300;
  attackFireCount = 0;
  waitTimer = 0;
  /** 正在转身打的方向和剩余时间 */
  aimDirection = null;
  aimTimer = 0;
  /** 见 BASE_HIT_PENALTY */
  basePenalty = 0;
  /** 这辆 bot 的子弹打掉了老鹰外墙的砖或打中老鹰 */
  onBaseHit() {
    this.basePenalty = BASE_HIT_PENALTY;
  }
  move(tank2, ctx, delta) {
    this.basePenalty = Math.max(0, this.basePenalty - delta);
    if (this.aimDirection != null) {
      this.aimTimer -= delta;
      if (this.aimTimer > 0) {
        return tank2.direction === this.aimDirection ? null : { type: "turn", direction: this.aimDirection };
      }
      this.aimDirection = null;
    }
    switch (this.phase) {
      case "planning":
        this.plan(tank2, ctx);
        return null;
      case "following": {
        this.digging = this.digRoute && this.follower.advancing(tank2) != null && shouldDig(ctx.map, tank2);
        if (this.digging) {
          return null;
        }
        const { move, status } = this.follower.step(tank2, delta);
        if (status === "blocked") {
          this.plan(tank2, ctx);
        } else if (status === "arrived") {
          this.arrive();
        }
        return move;
      }
      case "attackTurning":
        this.phase = "attackFiring";
        if (ctx.map.eagle == null) {
          return null;
        }
        return {
          type: "turn",
          direction: new RelativePosition(tank2, ctx.map.eagle).getPrimaryDirection()
        };
      case "attackFiring":
        return null;
      case "waiting":
        this.waitTimer -= delta;
        if (this.waitTimer <= 0) {
          this.phase = "planning";
        }
        return null;
    }
  }
  fire(tank2, ctx, delta) {
    return this.wantFire(tank2, ctx, delta) && !(this.basePenalty > 0 && this.aimsAtBase(tank2, ctx));
  }
  wantFire(tank2, ctx, delta) {
    if (this.phase === "following" && this.digging) {
      return true;
    }
    if (this.aimDirection != null) {
      return tank2.direction === this.aimDirection;
    }
    return this.phase === "attackFiring" ? this.attackFire(tank2, ctx) : this.simpleFire(tank2, ctx, delta);
  }
  plan(tank2, ctx) {
    const start = getTankSpot(tank2);
    const attack = ctx.random() < rampedChance(ATTACK_CHANCE, ATTACK_RAMP, ctx.time);
    if (attack && this.basePenalty <= 0 && ctx.map.eagle != null && !ctx.map.eagleBroken) {
      this.goalIsEagle = true;
      const eagleSpot = getTankSpot(ctx.map.eagle);
      const weakSpots = around(eagleSpot);
      const estMap = calculateFireEstimateMap(weakSpots, ctx.map);
      const candidates2 = [...estMap.keys()].filter(
        (t) => ctx.spots[t]?.canPass && getFireResist(estMap.get(t)) <= 8
      );
      if (candidates2.length > 0) {
        const target = candidates2[Math.floor(ctx.random() * candidates2.length)];
        this.attackFireCount = getAIFireCount(estMap.get(target));
        const walk = findPath(ctx.spots, start, target);
        const dig = digDistances(ctx.map, start, { layerCost: DIG_LAYER_COST });
        this.digRoute = dig.dist[target] < (walk == null ? Infinity : walk.length - 1);
        this.beginPath(tank2, this.digRoute ? digPath(dig, target) : walk);
        return;
      }
    }
    this.goalIsEagle = false;
    this.digRoute = false;
    const path = findPath(ctx.spots, start, randomPassableSpot(ctx.spots, ctx.random));
    this.beginPath(tank2, path);
  }
  beginPath(tank2, path) {
    if (!this.follower.begin(tank2, path)) {
      this.phase = "waiting";
      this.waitTimer = 200;
    } else if (this.follower.done) {
      this.arrive();
    } else {
      this.phase = "following";
    }
  }
  arrive() {
    this.phase = this.goalIsEagle ? "attackTurning" : "planning";
  }
  simpleFire(tank2, ctx, delta) {
    this.fireTimer -= delta;
    if (this.fireTimer > 0) {
      return false;
    }
    this.fireTimer = bulletInterval(tank2);
    const aim = this.phase === "following" ? this.sideTarget(tank2, ctx) : null;
    if (aim != null && ctx.random() < rampedChance(AIM_CHANCE, AIM_RAMP, ctx.time)) {
      this.aimDirection = aim;
      this.aimTimer = AIM_HOLD;
      return false;
    }
    return determineFire(tank2, getEnv(ctx.map, ctx.tanks, tank2), ctx.random);
  }
  /** 炮口以外的方向上，AIM_RANGE 以内开火打得到的玩家所在方向 */
  sideTarget(tank2, ctx) {
    for (const direction of DIRECTIONS) {
      if (direction === tank2.direction) continue;
      const lane = openLane(ctx.map, tank2, direction, AIM_RANGE);
      if (lane != null && ctx.tanks.some((t) => t.side === "player" && t.alive && testCollide(lane, t.rect(), -0.01))) {
        return direction;
      }
    }
    return null;
  }
  /** 这一枪打到的是老鹰外墙或老鹰；bot 子弹穿过 bot，所以只看玩家挡没挡着 */
  aimsAtBase(tank2, ctx) {
    const players = ctx.tanks.filter((t) => t.side === "player");
    return scanLane(ctx.map, players, tank2, tank2, tank2.direction).hit.kind === "eagle";
  }
  attackFire(tank2, ctx) {
    if (this.attackFireCount <= 0 || this.basePenalty > 0) {
      this.phase = "planning";
      return false;
    }
    const active = ctx.bullets.filter((b) => b.tankId === tank2.tankId && !b.dead).length;
    const canFire2 = tank2.cooldown <= 0 && active < bulletLimit(tank2);
    if (canFire2) {
      this.attackFireCount -= 1;
    }
    return canFire2;
  }
};

// ../battle-city/src/engine/ai/defense.ts
var MIN_SAVING = 12;
var MAX_ROUTE_COST = 24;
function toSpot(pos) {
  if (pos.x < 0 || pos.y < 0 || pos.x > FIELD_SIZE - BLOCK_SIZE || pos.y > FIELD_SIZE - BLOCK_SIZE) {
    return null;
  }
  return (pos.y + 8) / 8 * N + (pos.x + 8) / 8;
}
function interceptSpots(map) {
  const eagle = map.eagle;
  if (eagle == null) {
    return [];
  }
  const gap = 1.5 * BLOCK_SIZE;
  const shifts = [0, -8, 8];
  const sides = [
    shifts.map((d) => ({ x: eagle.x + d, y: eagle.y - gap })),
    shifts.map((d) => ({ x: eagle.x + d, y: eagle.y + gap })),
    shifts.map((d) => ({ x: eagle.x - gap, y: eagle.y + d })),
    shifts.map((d) => ({ x: eagle.x + gap, y: eagle.y + d }))
  ];
  const spots = [];
  for (const positions of sides) {
    const valid = positions.map(toSpot).filter((t) => t != null && diggable(map, t));
    const spot = valid.find((t) => !hasBricks(map, t)) ?? valid[0];
    if (spot != null) spots.push(spot);
  }
  return spots;
}
var cache = /* @__PURE__ */ new WeakMap();
function defenseRoutes(map) {
  const cached = cache.get(map);
  if (cached?.version === map.version) {
    return cached.routes;
  }
  const spots = interceptSpots(map);
  const routes = [];
  spots.forEach((a, i) => {
    const dig = digDistances(map, a);
    const walk = hasBricks(map, a) ? null : digDistances(map, a, { layerCost: Infinity });
    for (const b of spots.slice(i + 1)) {
      const walkDist = walk == null || hasBricks(map, b) ? Infinity : walk.dist[b];
      if (dig.dist[b] <= MAX_ROUTE_COST && walkDist - dig.dist[b] >= MIN_SAVING) {
        routes.push(digPath(dig, b));
      }
    }
  });
  cache.set(map, { version: map.version, routes });
  return routes;
}

// ../battle-city/src/engine/ai/eagle-threat.ts
var MAX_BRICKS = 3;
var HIT_OFFSET = 9;
var DIRECTIONS2 = ["up", "down", "left", "right"];
function eagleFireSpots(ctx) {
  const eagle = ctx.map.eagle;
  if (eagle == null || ctx.map.eagleBroken) return [];
  const result = [];
  for (let t = 0; t < N * N; t += 1) {
    if (!ctx.spots[t]?.canPass) continue;
    const pos = spotToTankPos(t);
    const rel = new RelativePosition(pos, eagle);
    const aims = DIRECTIONS2.some((direction) => {
      const { length, offset } = rel.getForwardInfo(direction);
      if (length <= 0 || offset > HIT_OFFSET) return false;
      const { hit, bricks } = scanLane(ctx.map, [], null, pos, direction);
      return hit.kind === "eagle" && bricks <= MAX_BRICKS;
    });
    if (aims) result.push(t);
  }
  return result;
}
function eagleReachSteps(ctx) {
  const dist = new Int32Array(N * N).fill(-1);
  let frontier = eagleFireSpots(ctx);
  for (const t of frontier) dist[t] = 0;
  let step2 = 0;
  while (frontier.length > 0) {
    step2 += 1;
    const next = [];
    for (const u of frontier) {
      for (const dir of dirs) {
        const v = dir(u);
        if (v == null || dist[v] !== -1 || !ctx.spots[v]?.canPass) continue;
        dist[v] = step2;
        next.push(v);
      }
    }
    frontier = next;
  }
  return dist;
}
function eagleReachTime(bot, steps) {
  const d = steps[getTankSpot(bot)];
  return d < 0 ? Infinity : d * 8 / moveSpeed(bot);
}

// ../battle-city/src/engine/ai/self-defense.ts
var THREAT_HORIZON = 600;
var AIM_RANGE2 = 6 * BLOCK_SIZE;
var DUEL_RANGE = 3 * BLOCK_SIZE;
var CROSS_RANGE = 3 * BLOCK_SIZE;
var EXPOSURE_COST = 1;
var EPS3 = 0.01;
var DIRECTIONS3 = ["up", "down", "left", "right"];
var OPPOSITE = {
  up: "down",
  down: "up",
  left: "right",
  right: "left"
};
function shielded(map, bullet, from, to) {
  const between2 = getDirectionInfo(bullet.direction).axis === "x" ? { x: from, y: bullet.y, width: to - from, height: BULLET_SIZE } : { x: bullet.x, y: from, width: BULLET_SIZE, height: to - from };
  return map.collideBrick(between2, -EPS3) || map.collideSteel(between2, -EPS3);
}
function incomingBullet(tank2, ctx) {
  let first = null;
  let firstTime = Infinity;
  for (const bullet of ctx.bullets) {
    if (bullet.dead || bullet.side !== "bot") continue;
    const { axis, delta } = getDirectionInfo(bullet.direction);
    const cross = axis === "x" ? "y" : "x";
    if (bullet[cross] + BULLET_SIZE <= tank2[cross] || bullet[cross] >= tank2[cross] + TANK_SIZE) {
      continue;
    }
    const [lo, hi] = delta > 0 ? [bullet[axis] + BULLET_SIZE, tank2[axis]] : [tank2[axis] + TANK_SIZE, bullet[axis]];
    const time = (hi - lo) / bullet.speed;
    if (hi < lo || time > THREAT_HORIZON || time >= firstTime) continue;
    if (shielded(ctx.map, bullet, lo, hi)) continue;
    first = bullet;
    firstTime = time;
  }
  return first;
}
function counterFire(tank2, ctx, bullet) {
  const cross = getDirectionInfo(bullet.direction).axis === "x" ? "y" : "x";
  const face = OPPOSITE[bullet.direction];
  const after = isPerpendicular(face, tank2.direction) ? { x: tank2.rx, y: tank2.ry } : tank2;
  const own = ctx.bullets.filter((b) => b.tankId === tank2.tankId && !b.dead).length;
  const ready = tank2.cooldown <= 0 && own < bulletLimit(tank2);
  if (!ready || Math.abs(bullet[cross] - (after[cross] + BULLET_OFFSET)) >= BULLET_SIZE) {
    return null;
  }
  return { move: tank2.direction === face ? null : { type: "turn", direction: face } };
}
function stepsIntoBullet(tank2, ctx) {
  const { axis: moveAxis, delta: sign } = getDirectionInfo(tank2.direction);
  const speed = moveSpeed(tank2);
  for (const bullet of ctx.bullets) {
    if (bullet.dead || bullet.side !== "bot") continue;
    const { axis, delta } = getDirectionInfo(bullet.direction);
    if (axis === moveAxis) continue;
    const gap = delta > 0 ? tank2[axis] - (bullet[axis] + BULLET_SIZE) : bullet[axis] - (tank2[axis] + TANK_SIZE);
    const leave = (gap + TANK_SIZE + BULLET_SIZE) / bullet.speed;
    const arrive = Math.max(0, gap / bullet.speed);
    if (leave < 0 || arrive > THREAT_HORIZON) continue;
    const lane = bullet[moveAxis];
    const c = tank2[moveAxis];
    const enter = (sign > 0 ? lane - TANK_SIZE - c : c - lane - BULLET_SIZE) / speed;
    const exit = (sign > 0 ? lane + BULLET_SIZE - c : c + TANK_SIZE - lane) / speed;
    if (enter <= 0 || exit <= 0 || enter >= leave || arrive >= exit) continue;
    const [lo, hi] = delta > 0 ? [bullet[axis], tank2[axis] + TANK_SIZE] : [tank2[axis], bullet[axis]];
    if (shielded(ctx.map, bullet, lo, hi)) continue;
    return true;
  }
  return false;
}
function exposureCosts(ctx) {
  const costs = new Float64Array(N * N);
  for (const bot of ctx.tanks) {
    const lane = bot.side === "bot" ? aimLane(ctx, bot, AIM_RANGE2) : null;
    if (lane == null) continue;
    for (let t = 0; t < N * N; t += 1) {
      if (testCollide(lane, tankRectAt(spotToTankPos(t)), -EPS3)) costs[t] += EXPOSURE_COST * bot.hp;
    }
  }
  return costs;
}
function aimLane(ctx, bot, range) {
  if (!bot.alive || bot.frozenTimeout > 0) return null;
  return openLane(ctx.map, bot, bot.direction, range);
}
function avoidAim(tank2, ctx) {
  const bots = ctx.tanks.filter((t) => t.side === "bot");
  const covers = (lane) => lane != null && testCollide(lane, tank2.rect(), -EPS3);
  const close = bots.find((bot) => bot.hp > 1 && covers(aimLane(ctx, bot, DUEL_RANGE)));
  const out2 = close == null ? void 0 : sidestep(tank2, ctx, close, "out");
  if (out2 !== void 0) return out2;
  const cross = (bot) => getDirectionInfo(bot.direction).axis === "x" ? "y" : "x";
  const misaligned = bots.find(
    (bot) => covers(aimLane(ctx, bot, AIM_RANGE2)) && Math.abs(bot[cross(bot)] - tank2[cross(bot)]) >= BULLET_SIZE
  );
  return misaligned == null ? void 0 : sidestep(tank2, ctx, misaligned, "align");
}
function tankRectAt(pos) {
  return { x: pos.x, y: pos.y, width: TANK_SIZE, height: TANK_SIZE };
}
function canShift(tank2, ctx, pos, cross, amount) {
  const swept = tankRectAt(pos);
  swept[cross === "x" ? "width" : "height"] += Math.abs(amount);
  if (amount < 0) swept[cross] += amount;
  if (swept.x < 0 || swept.y < 0 || swept.x + swept.width > FIELD_SIZE || swept.y + swept.height > FIELD_SIZE) {
    return false;
  }
  const { map } = ctx;
  if (map.collideBrick(swept, -EPS3) || map.collideSteel(swept, -EPS3) || map.collideRiver(swept, -EPS3) || map.eagle != null && testCollide(tankRectAt(map.eagle), swept, -EPS3)) {
    return false;
  }
  return !ctx.tanks.some((t) => t !== tank2 && t.alive && testCollide(t.rect(), swept, -EPS3));
}
function sidestep(tank2, ctx, bot, mode) {
  const cross = getDirectionInfo(bot.direction).axis === "x" ? "y" : "x";
  let best = null;
  for (const direction of DIRECTIONS3) {
    const { axis, delta: sign } = getDirectionInfo(direction);
    if (axis !== cross) continue;
    const pos = isPerpendicular(direction, tank2.direction) ? { x: tank2.rx, y: tank2.ry } : tank2;
    const shift = mode === "align" ? (bot[cross] - pos[cross]) * sign : sign > 0 ? ceil8(bot[cross] + BULLET_OFFSET + BULLET_SIZE) - pos[cross] : pos[cross] - floor8(bot[cross] + BULLET_OFFSET - TANK_SIZE);
    if (shift < 0 || mode === "out" && shift === 0) continue;
    const cost = shift + (direction === tank2.direction ? 0 : 1);
    if (best != null && cost >= best.cost) continue;
    if (shift > 0 && !canShift(tank2, ctx, pos, cross, sign * shift)) continue;
    best = { direction, shift, cost };
  }
  if (best == null) return void 0;
  if (tank2.direction !== best.direction) return { type: "turn", direction: best.direction };
  return best.shift > 0 ? { type: "forward", maxDistance: best.shift } : null;
}
function canFire(bot, ctx) {
  return bot.cooldown <= 0 && !ctx.bullets.some((b) => b.tankId === bot.tankId && !b.dead);
}
function holdBeforeAim(tank2, ctx, direction) {
  const now = tank2.rect();
  const lanes = [];
  for (const bot of ctx.tanks) {
    if (bot.side !== "bot" || !canFire(bot, ctx)) continue;
    const lane = aimLane(ctx, bot, CROSS_RANGE);
    if (lane != null && !testCollide(lane, now, -EPS3)) lanes.push(lane);
  }
  const inLane = (rect) => lanes.some((lane) => testCollide(lane, rect, -EPS3));
  const from = isPerpendicular(direction, tank2.direction) ? { x: tank2.rx, y: tank2.ry } : tank2;
  const { axis, delta: sign } = getDirectionInfo(direction);
  const next = sign > 0 ? floor8(from[axis]) + 8 : ceil8(from[axis]) - 8;
  const swept = tankRectAt(from);
  swept[axis === "x" ? "width" : "height"] += Math.abs(next - from[axis]);
  if (sign < 0) swept[axis] = next;
  if (!inLane(swept)) return void 0;
  const { axis: own, delta: facing } = getDirectionInfo(tank2.direction);
  const coord = tank2[own];
  if (Math.abs(coord - round8(coord)) < EPS3) return null;
  const targets = facing > 0 ? [ceil8(coord), floor8(coord)] : [floor8(coord), ceil8(coord)];
  for (const target of targets) {
    const pos = { x: tank2.x, y: tank2.y, [own]: target };
    if (inLane(tankRectAt(pos)) || !canShift(tank2, ctx, tank2, own, target - coord)) continue;
    return target === targets[0] ? { type: "forward", maxDistance: Math.abs(target - coord) } : { type: "turn", direction: OPPOSITE[tank2.direction] };
  }
  return null;
}

// ../battle-city/src/engine/ai/teammate-brain.ts
var REPLAN_INTERVAL = 300;
var EAGLE_THREAT_TIME = 4e3;
var MAX_FIRE_THROUGH_BRICK = 6 * BLOCK_SIZE;
var ALIGN_TOLERANCE = 4;
var DANGER_BONUS = 40;
var POWER_UP_BONUS = { eager: 60, withHuman: 10 };
var OPEN_DEFENSE_BONUS = 30;
var SIDE_PENALTY = 5;
var GUARD_OFFSET_COST = 4;
var MAX_AIM_WAIT = 1e3;
var AVOID_DURATION = 2e3;
var STALL_LIMIT = 1500;
var BAN_DURATION = 5e3;
var BAN_RADIUS = 2;
var DIRECTIONS4 = ["up", "down", "left", "right"];
function startSpot(map, tank2) {
  const around2 = (v) => [
    Math.round((v + 8) / 8),
    Math.floor((v + 8) / 8),
    Math.ceil((v + 8) / 8)
  ];
  for (const row of around2(tank2.y)) {
    for (const col of around2(tank2.x)) {
      if (diggable(map, row * N + col)) return row * N + col;
    }
  }
  return null;
}
function tankRectAt2(t) {
  return { ...spotToTankPos(t), width: BLOCK_SIZE, height: BLOCK_SIZE };
}
function spotsOn(powerUp) {
  const spots = [];
  for (let t = 0; t < N * N; t += 1) {
    if (testCollide(powerUp.rect(), tankRectAt2(t), -0.5)) spots.push(t);
  }
  return spots;
}
function nearest(graph, spots) {
  return Math.min(...spots.map((t) => graph.dist[t]));
}
function sidePenalty(pos, side) {
  const center = pos.x + BLOCK_SIZE / 2 - FIELD_SIZE / 2;
  return side !== 0 && Math.sign(center) === -side ? SIDE_PENALTY : 0;
}
var TeammateBrain = class {
  follower = new PathFollower();
  goal = null;
  following = false;
  /** 已经在目标上，或者没有目标 */
  arrived = true;
  digging = false;
  /** 正在对射抵消来弹，或者被 bot 正对着在调整站位；完了要按新位置重新规划 */
  countering = false;
  evading = false;
  /** 等子弹从前面过去 */
  holding = false;
  /** 已经在 bot 射线前等了多久 */
  aimWait = 0;
  /** 上次规划时有 bot 很快就能打到老鹰 */
  eagleThreatened = false;
  replanTimer = 0;
  stall = 0;
  lastX = NaN;
  lastY = NaN;
  /** spot → 到这个时刻（ctx.time）之前不再选它当目标 */
  banned = /* @__PURE__ */ new Map();
  /** spot → 到这个时刻之前寻路不经过它 */
  avoided = /* @__PURE__ */ new Map();
  move(tank2, ctx, delta) {
    this.watchStall(tank2, ctx, delta);
    this.digging = false;
    this.holding = false;
    const threat = tank2.helmetDuration > 0 ? null : incomingBullet(tank2, ctx);
    const counter = threat == null ? null : counterFire(tank2, ctx, threat);
    if (counter != null) {
      this.countering = true;
      return counter.move;
    }
    const evade = tank2.helmetDuration > 0 ? void 0 : avoidAim(tank2, ctx);
    if (evade !== void 0) {
      this.evading = true;
      return evade;
    }
    if (this.countering || this.evading) {
      this.countering = false;
      this.evading = false;
      this.following = false;
      this.replanTimer = 0;
    }
    this.replanTimer -= delta;
    if (this.replanTimer <= 0) {
      this.replanTimer = REPLAN_INTERVAL;
      this.plan(tank2, ctx);
    }
    if (this.following) {
      if (this.follower.advancing(tank2) != null && shouldDig(ctx.map, tank2)) {
        this.digging = true;
        return null;
      }
      if (this.follower.advancing(tank2) != null && stepsIntoBullet(tank2, ctx)) {
        this.holding = true;
        return null;
      }
      const heading = this.follower.heading();
      const hold = heading == null || this.eagleThreatened ? void 0 : holdBeforeAim(tank2, ctx, heading);
      if (hold === void 0) {
        this.aimWait = 0;
      } else if (this.aimWait < MAX_AIM_WAIT) {
        this.aimWait += delta;
        this.holding = true;
        return hold;
      }
      const { move, status } = this.follower.step(tank2, delta);
      if (status === "blocked") {
        this.avoidAhead(tank2, ctx);
        this.following = false;
        this.replanTimer = 0;
        return null;
      }
      if (status === "arrived") {
        this.following = false;
        this.arrived = true;
      }
      return move;
    }
    if (this.goal?.face != null && tank2.direction !== this.goal.face) {
      return { type: "turn", direction: this.goal.face };
    }
    return null;
  }
  fire(tank2, ctx) {
    if (this.digging || this.countering) {
      return true;
    }
    const { hit, bricks } = scanLane(ctx.map, ctx.tanks, tank2, tank2, tank2.direction);
    return hit.kind === "bot" && (bricks === 0 || hit.distance <= MAX_FIRE_THROUGH_BRICK);
  }
  /** 被 bot、队友或打不到的砖堵住时 PathFollower 会一直重试同一条路，这里负责换目标 */
  watchStall(tank2, ctx, delta) {
    const moved = tank2.x !== this.lastX || tank2.y !== this.lastY;
    this.lastX = tank2.x;
    this.lastY = tank2.y;
    if (moved || this.arrived || this.digging || this.countering || this.evading || this.holding || tank2.frozenTimeout > 0 || this.goal == null) {
      this.stall = 0;
      return;
    }
    this.stall += delta;
    if (this.stall >= STALL_LIMIT) {
      for (let dr = -BAN_RADIUS; dr <= BAN_RADIUS; dr += 1) {
        for (let dc = -BAN_RADIUS; dc <= BAN_RADIUS; dc += 1) {
          this.banned.set(this.goal.spot + dr * N + dc, ctx.time + BAN_DURATION);
        }
      }
      this.stall = 0;
      this.following = false;
      this.replanTimer = 0;
    }
  }
  /** 挡路的坦克占着的 spot 暂时不走；不是坦克挡路时（砖、钢的边角）就是正前方那一格 */
  avoidAhead(tank2, ctx) {
    const { axis, delta } = getDirectionInfo(tank2.direction);
    const front = tank2.rect();
    if (delta > 0) front[axis] += BLOCK_SIZE;
    else front[axis] -= 1;
    if (axis === "x") front.width = 1;
    else front.height = 1;
    const blockers = ctx.tanks.filter((t) => t !== tank2 && t.alive && testCollide(t.rect(), front, -0.01)).map((t) => t.rect());
    const rects = blockers.length > 0 ? blockers : [front];
    for (let t = 0; t < N * N; t += 1) {
      if (rects.some((rect) => testCollide(rect, tankRectAt2(t), -0.01))) {
        this.avoided.set(t, ctx.time + AVOID_DURATION);
      }
    }
  }
  plan(tank2, ctx) {
    const start = startSpot(ctx.map, tank2);
    const goal = start == null ? null : this.chooseGoal(tank2, ctx, start);
    if (start == null || goal == null) {
      this.goal = null;
      this.following = false;
      this.arrived = true;
      return;
    }
    if (this.goal?.spot === goal.spot && this.following) {
      this.goal = goal;
      return;
    }
    this.goal = goal;
    const path = goal.route == null ? digPath(goal.graph, goal.spot) : [...digPath(goal.graph, goal.route[0]) ?? [], ...goal.route.slice(1)];
    this.following = goal.spot !== start && this.follower.begin(tank2, path);
    if (this.following && this.follower.done) {
      this.following = false;
    }
    this.arrived = !this.following;
  }
  chooseGoal(tank2, ctx, start) {
    const avoid = (t) => (this.avoided.get(t) ?? -Infinity) > ctx.time;
    const exposure = exposureCosts(ctx);
    const dig = digDistances(ctx.map, start, { avoid, extraCost: (t) => exposure[t] });
    const side = this.side(tank2, ctx);
    const open = (goal) => goal != null && (this.banned.get(goal.spot) ?? -Infinity) <= ctx.time;
    let goals = [
      ...this.shootingGoals(tank2, ctx, start, dig, side),
      ...this.powerUpGoals(tank2, ctx, dig),
      ...side === 0 ? this.defenseGoals(ctx, dig, start) : []
    ].filter(open);
    if (goals.length === 0) {
      goals = this.guardGoals(ctx, dig, side).filter(open);
    }
    return goals.reduce(
      (best, g) => best == null || g.cost < best.cost ? g : best,
      null
    );
  }
  shootingGoals(tank2, ctx, start, graph, side) {
    const bots = ctx.tanks.filter((t) => t.side === "bot" && t.alive);
    const others = ctx.tanks.filter((t) => t !== tank2 && t.alive);
    const reach = eagleReachSteps(ctx);
    const dangerous = (bot) => eagleReachTime(bot, reach) <= EAGLE_THREAT_TIME;
    this.eagleThreatened = bots.some(dangerous);
    const goals = [];
    for (let t = 0; t < N * N && bots.length > 0; t += 1) {
      if (graph.dist[t] === Infinity) continue;
      const pos = spotToTankPos(t);
      const occupied = others.some((other) => testCollide(other.rect(), tankRectAt2(t), -0.01));
      if (occupied && t !== start) continue;
      for (const bot of bots) {
        const rel = new RelativePosition(pos, bot);
        for (const face of DIRECTIONS4) {
          const { length, offset } = rel.getForwardInfo(face);
          if (length <= 0 || offset > ALIGN_TOLERANCE) continue;
          const { hit, bricks } = scanLane(ctx.map, ctx.tanks, tank2, pos, face);
          if (hit.kind !== "bot" || bricks > 0 && hit.distance > MAX_FIRE_THROUGH_BRICK) {
            continue;
          }
          const bonus = dangerous(bot) ? DANGER_BONUS : 0;
          const cost = graph.dist[t] + sidePenalty(pos, side) + bricks * BRICK_LAYER_COST - bonus;
          goals.push({ spot: t, face, cost, graph });
        }
      }
    }
    return goals;
  }
  powerUpGoals(tank2, ctx, graph) {
    const powerUps = ctx.powerUps.filter((p2) => !p2.dead);
    if (powerUps.length === 0) {
      return [];
    }
    const humanPlaying = ctx.players.some((p2, i) => p2 != null && ctx.pilots[i] === "human");
    const mate = ctx.players.find((p2) => p2 != null && p2 !== tank2 && p2.alive);
    const mateStart = humanPlaying || mate == null ? null : startSpot(ctx.map, mate);
    const mateGraph = mateStart == null ? null : digDistances(ctx.map, mateStart);
    const goals = [];
    for (const powerUp of powerUps) {
      const spots = spotsOn(powerUp);
      let bonus = humanPlaying ? POWER_UP_BONUS.withHuman : POWER_UP_BONUS.eager;
      if (mateGraph != null) {
        const mine = nearest(graph, spots);
        const theirs = nearest(mateGraph, spots);
        const nearer = mine < theirs || mine === theirs && ctx.players.indexOf(tank2) === 0;
        if (!nearer) continue;
      }
      for (const t of spots) {
        if (graph.dist[t] === Infinity) continue;
        goals.push({ spot: t, face: null, cost: graph.dist[t] - bonus, graph });
      }
    }
    return goals;
  }
  /** 每条开路路线从近的一端打到另一端；已经在路线上时朝还有砖的那头接着打 */
  defenseGoals(ctx, graph, start) {
    const goals = [];
    for (const route of defenseRoutes(ctx.map)) {
      const k = route.indexOf(start);
      let ordered;
      if (k !== -1) {
        const bricksAfter = route.slice(k + 1).some((t) => hasBricks(ctx.map, t));
        ordered = bricksAfter ? route.slice(k) : route.slice(0, k + 1).reverse();
      } else {
        const fromHead = graph.dist[route[0]] <= graph.dist[route[route.length - 1]];
        ordered = fromHead ? route : [...route].reverse();
      }
      const cost = graph.dist[ordered[0]] - OPEN_DEFENSE_BONUS;
      if (cost === Infinity || ordered.length < 2) continue;
      goals.push({ spot: ordered[ordered.length - 1], face: null, cost, graph, route: ordered });
    }
    return goals;
  }
  /** 回老鹰旁边守着。双人时各守一侧，单人守在正上方 */
  guardGoals(ctx, graph, side) {
    const eagle = ctx.map.eagle;
    if (eagle == null) {
      return [];
    }
    const target = side === 0 ? { x: eagle.x, y: eagle.y - 1.5 * BLOCK_SIZE } : { x: eagle.x + side * 1.5 * BLOCK_SIZE, y: eagle.y };
    const goals = [];
    for (let t = 0; t < N * N; t += 1) {
      if (graph.dist[t] === Infinity) continue;
      const pos = spotToTankPos(t);
      const offset = (Math.abs(pos.x - target.x) + Math.abs(pos.y - target.y)) / 8;
      goals.push({ spot: t, face: "up", cost: graph.dist[t] + offset * GUARD_OFFSET_COST, graph });
    }
    return goals;
  }
  /** 双人且两人都在场时 P1 管左半场（-1）、P2 管右半场（1）；否则整个场地都管（0） */
  side(tank2, ctx) {
    if (ctx.players.filter((p2) => p2 != null).length < 2) {
      return 0;
    }
    return ctx.players.indexOf(tank2) === 0 ? -1 : 1;
  }
};

// ../battle-city/src/engine/physics/bullet-collision.ts
function getMBR(...rects) {
  let left2 = Infinity;
  let top = Infinity;
  let right2 = -Infinity;
  let bottom = -Infinity;
  for (const r of rects) {
    left2 = Math.min(left2, r.x);
    top = Math.min(top, r.y);
    right2 = Math.max(right2, r.x + r.width);
    bottom = Math.max(bottom, r.y + r.height);
  }
  return { x: left2, y: top, width: right2 - left2, height: bottom - top };
}
function bulletMBR(bullet) {
  return getMBR(bullet.lastRect(), bullet.rect());
}
var BULLET_EXPLOSION_SPREAD = 4;
var BULLET_EXPLOSION_THRESHOLD = 0.01;
function spreadBullet(bullet) {
  const r = bullet.rect();
  const v = BULLET_EXPLOSION_SPREAD + BULLET_EXPLOSION_THRESHOLD;
  if (bullet.direction === "up" || bullet.direction === "down") {
    r.x -= v;
    r.width += 2 * v;
    r.y -= BULLET_EXPLOSION_THRESHOLD;
    r.height += BULLET_EXPLOSION_THRESHOLD;
  } else {
    r.x -= BULLET_EXPLOSION_THRESHOLD;
    r.width += 2 * BULLET_EXPLOSION_THRESHOLD;
    r.y -= v;
    r.height += 2 * v;
  }
  return r;
}
var rotateDirectionMap = {
  up: "right",
  right: "down",
  down: "left",
  left: "up"
};
function rotate(b) {
  return {
    ...b,
    direction: rotateDirectionMap[b.direction],
    x: -b.y,
    y: b.x,
    lastX: -b.lastY,
    lastY: b.lastX
  };
}
function calculateHitTime(b1, b2) {
  if (b1.direction === "up") {
    if (b2.direction === "down") {
      return (b1.lastY - b2.lastY - BULLET_SIZE) / (b1.speed + b2.speed);
    } else if (b2.direction === "up") {
      if (b1.lastY === b2.lastY) {
        return -1;
      }
      if (b1.lastY < b2.lastY) {
        return (b2.lastY - b1.lastY - BULLET_SIZE) / (b2.speed - b1.speed);
      } else {
        return calculateHitTime(b2, b1);
      }
    } else if (b2.direction === "left") {
      const hitArea = { x: b1.x, y: b2.y, width: BULLET_SIZE, height: BULLET_SIZE };
      const time1 = (b1.lastY - b2.lastY - BULLET_SIZE) / b1.speed;
      const b2XAtTime1 = b2.lastX - b2.speed * time1;
      if (testCollide(hitArea, { x: b2XAtTime1, y: b2.y, width: BULLET_SIZE, height: BULLET_SIZE })) {
        return time1;
      }
      const time2 = (b2.lastX - b1.lastX - BULLET_SIZE) / b2.speed;
      const b1YAtTime2 = b1.lastY - b1.speed * time2;
      if (testCollide(hitArea, { x: b1.x, y: b1YAtTime2, width: BULLET_SIZE, height: BULLET_SIZE })) {
        return time2;
      }
      return -1;
    } else {
      const hitArea = { x: b1.x, y: b2.y, width: BULLET_SIZE, height: BULLET_SIZE };
      const time1 = (b1.lastY - b2.lastY - BULLET_SIZE) / b1.speed;
      const b2XAtTime1 = b2.lastX + b2.speed * time1;
      if (testCollide(hitArea, { x: b2XAtTime1, y: b2.y, width: BULLET_SIZE, height: BULLET_SIZE })) {
        return time1;
      }
      const time2 = (b1.lastX - b2.lastX - BULLET_SIZE) / b2.speed;
      const b1YAtTime2 = b1.lastY - b1.speed * time2;
      if (testCollide(hitArea, { x: b1.x, y: b1YAtTime2, width: BULLET_SIZE, height: BULLET_SIZE })) {
        return time2;
      }
      return -1;
    }
  } else {
    return calculateHitTime(rotate(b1), rotate(b2));
  }
}
function moveFromLast(b, time) {
  const distance = b.speed * time;
  switch (b.direction) {
    case "up":
      return { x: b.lastX, y: b.lastY - distance };
    case "down":
      return { x: b.lastX, y: b.lastY + distance };
    case "left":
      return { x: b.lastX - distance, y: b.lastY };
    case "right":
      return { x: b.lastX + distance, y: b.lastY };
  }
}
function getBulletCollision(b1, b2, delta) {
  if (!testCollide(bulletMBR(b1), bulletMBR(b2))) {
    return null;
  }
  const hitTime = calculateHitTime(b1, b2);
  if (hitTime >= 0 && hitTime <= delta) {
    return [moveFromLast(b1, hitTime), moveFromLast(b2, hitTime)];
  }
  return null;
}
function explosionPosFromRects(bullet, rects) {
  if (bullet.direction === "right") {
    const left2 = rects.reduce((m, r) => Math.min(m, r.x), Infinity);
    return { x: left2 - BULLET_SIZE, y: bullet.y };
  } else if (bullet.direction === "left") {
    const right2 = rects.reduce((m, r) => Math.max(m, r.x + r.width), -Infinity);
    return { x: right2, y: bullet.y };
  } else if (bullet.direction === "up") {
    const bottom = rects.reduce((m, r) => Math.max(m, r.y + r.height), -Infinity);
    return { x: bullet.x, y: bottom };
  } else {
    const top = rects.reduce((m, r) => Math.min(m, r.y), Infinity);
    return { x: bullet.x, y: top - BULLET_SIZE };
  }
}
function borderCollisionRect(fieldSize) {
  return { x: fieldSize, y: fieldSize, width: -fieldSize, height: -fieldSize };
}

// ../battle-city/src/engine/systems/bullet.ts
function emptyCollisions() {
  return {
    rects: [],
    explode: false,
    any: false,
    hitBrick: false,
    hitSteel: false,
    hitBorder: false,
    stop: null
  };
}
function eagleRect(eagle) {
  return { x: eagle.x, y: eagle.y, width: BLOCK_SIZE, height: BLOCK_SIZE };
}
function keepEarlier(b, c, p2) {
  const travelled = (q) => Math.abs(q.x - b.lastX) + Math.abs(q.y - b.lastY);
  if (c.stop == null || travelled(p2) < travelled(c.stop)) {
    c.stop = p2;
  }
}
function updateBullets(bullets, map, explosions, audio, delta, tanks, hits) {
  if (bullets.length === 0) {
    return [];
  }
  for (const b of bullets) {
    b.lastX = b.x;
    b.lastY = b.y;
    const { axis, delta: sign } = getDirectionInfo(b.direction);
    if (axis === "x") {
      b.x += sign * b.speed * delta;
    } else {
      b.y += sign * b.speed * delta;
    }
  }
  const infoMap = /* @__PURE__ */ new Map();
  const info = (b) => {
    let c = infoMap.get(b.bulletId);
    if (c == null) {
      c = emptyCollisions();
      infoMap.set(b.bulletId, c);
    }
    return c;
  };
  for (let i = 0; i < bullets.length; i += 1) {
    for (let j = i + 1; j < bullets.length; j += 1) {
      const hit = getBulletCollision(bullets[i], bullets[j], delta);
      if (hit != null) {
        const [p1, p2] = hit;
        const c1 = info(bullets[i]);
        const c2 = info(bullets[j]);
        c1.any = true;
        c2.any = true;
        c1.rects.push({ x: p1.x, y: p1.y, width: 0, height: 0 });
        c2.rects.push({ x: p2.x, y: p2.y, width: 0, height: 0 });
        keepEarlier(bullets[i], c1, p1);
        keepEarlier(bullets[j], c2, p2);
      }
    }
  }
  for (const b of bullets) {
    const stop = infoMap.get(b.bulletId)?.stop;
    if (stop != null) {
      b.x = stop.x;
      b.y = stop.y;
    }
  }
  if (map.eagle != null && !map.eagleBroken) {
    const box3 = eagleRect(map.eagle);
    for (const b of bullets) {
      if (testCollide(box3, bulletMBR(b))) {
        const c = info(b);
        c.any = true;
        c.explode = true;
        c.rects.push(box3);
      }
    }
  }
  for (const b of bullets) {
    const mbr = bulletMBR(b);
    const c = info(b);
    for (const t of map.brickIndicesIn(mbr)) {
      c.any = true;
      c.explode = true;
      c.hitBrick = true;
      c.rects.push(map.brickRectAt(t));
    }
    for (const t of map.steelIndicesIn(mbr)) {
      c.any = true;
      c.explode = true;
      c.hitSteel = true;
      c.rects.push(map.steelRectAt(t));
    }
    const border = borderCollisionRect(FIELD_SIZE);
    if (b.x <= 0 || b.x + BULLET_SIZE >= FIELD_SIZE || b.y <= 0 || b.y + BULLET_SIZE >= FIELD_SIZE) {
      c.any = true;
      c.explode = true;
      c.hitBorder = true;
      c.rects.push(border);
    }
  }
  for (const b of bullets) {
    const mbr = bulletMBR(b);
    const c = info(b);
    for (const tank2 of tanks) {
      if (!tank2.alive || tank2.tankId === b.tankId) {
        continue;
      }
      if (!testCollide(tank2.rect(), mbr, -0.02)) {
        continue;
      }
      if (b.side === "bot" && tank2.side === "bot") {
        continue;
      }
      c.any = true;
      if (tank2.side === "player" && tank2.helmetDuration > 0) {
        break;
      }
      c.explode = true;
      c.rects.push(tank2.rect());
      hits.push({ bullet: b, target: tank2 });
      break;
    }
  }
  const guard = eagleGuard(map);
  const baseHitters = [];
  for (const b of bullets) {
    const c = infoMap.get(b.bulletId);
    if (c == null || !c.any) {
      continue;
    }
    b.dead = true;
    if (!c.explode) {
      continue;
    }
    const pos = explosionPosFromRects(b, c.rects);
    b.x = pos.x;
    b.y = pos.y;
    explosions.push(new Explosion({ x: b.x + 2, y: b.y + 2 }, "small"));
    const spread = spreadBullet(b);
    const bricks = map.brickIndicesIn(spread);
    const hitsGuard = guard != null && bricks.some((t) => testCollide(guard, map.brickRectAt(t), -0.01));
    map.removeBricks(bricks);
    if (b.power >= STEEL_POWER) {
      map.removeSteels(map.steelIndicesIn(spread));
    }
    let hitsEagle = false;
    if (map.eagle != null && !map.eagleBroken && testCollide(eagleRect(map.eagle), spread)) {
      map.destroyEagle();
      hitsEagle = true;
    }
    if (b.side === "bot" && (hitsGuard || hitsEagle)) {
      baseHitters.push(b.tankId);
    }
    if (b.side === "player") {
      if (c.hitSteel || c.hitBorder) {
        audio.play("bullet_hit_1");
      } else if (c.hitBrick) {
        audio.play("bullet_hit_2");
      }
    }
  }
  let w2 = 0;
  for (let r = 0; r < bullets.length; r += 1) {
    if (!bullets[r].dead) {
      bullets[w2++] = bullets[r];
    }
  }
  bullets.length = w2;
  return baseHitters;
}

// ../battle-city/src/engine/systems/animation.ts
function updateAnimations(items, delta) {
  for (const item of items) {
    item.advance(delta);
  }
  let w2 = 0;
  for (let r = 0; r < items.length; r += 1) {
    if (!items[r].done) {
      items[w2++] = items[r];
    }
  }
  items.length = w2;
}

// ../battle-city/src/engine/entities/Bullet.ts
var nextBulletId = 1;
var Bullet = class {
  bulletId;
  side;
  tankId;
  direction;
  speed;
  power;
  x;
  y;
  lastX;
  lastY;
  /** 标记为待移除（命中/对撞/出界） */
  dead = false;
  constructor(init) {
    this.bulletId = nextBulletId++;
    this.side = init.side;
    this.tankId = init.tankId;
    this.direction = init.direction;
    this.speed = init.speed;
    this.power = init.power;
    this.x = init.x;
    this.y = init.y;
    this.lastX = init.x;
    this.lastY = init.y;
  }
  rect() {
    return { x: this.x, y: this.y, width: BULLET_SIZE, height: BULLET_SIZE };
  }
  lastRect() {
    return { x: this.lastX, y: this.lastY, width: BULLET_SIZE, height: BULLET_SIZE };
  }
};
function resetBulletIds() {
  nextBulletId = 1;
}

// ../battle-city/src/engine/systems/fire.ts
function bulletStartPosition(tank2) {
  switch (tank2.direction) {
    case "up":
      return { x: tank2.x + 6, y: tank2.y };
    case "down":
      return { x: tank2.x + 6, y: tank2.y + 13 };
    case "left":
      return { x: tank2.x, y: tank2.y + 6 };
    case "right":
      return { x: tank2.x + 13, y: tank2.y + 6 };
  }
}
function fireTank(tank2, shouldFire, delta, bullets, audio) {
  let nextCooldown = tank2.cooldown <= 0 ? 0 : tank2.cooldown - delta;
  if (tank2.cooldown <= 0 && shouldFire) {
    const active = bullets.filter((b) => b.tankId === tank2.tankId && !b.dead).length;
    if (active < bulletLimit(tank2)) {
      const { x, y } = bulletStartPosition(tank2);
      if (tank2.side === "player") {
        audio.play("bullet_shot");
      }
      bullets.push(
        new Bullet({
          side: tank2.side,
          tankId: tank2.tankId,
          direction: tank2.direction,
          speed: bulletSpeed(tank2),
          power: bulletPower(tank2),
          x,
          y
        })
      );
      nextCooldown = bulletInterval(tank2);
    }
  }
  tank2.cooldown = nextCooldown;
}

// ../battle-city/src/input/bindings.ts
var DIR_KEYS = ["up", "down", "left", "right"];
function directionCodes(control) {
  return DIR_KEYS.map((k) => control[k]);
}
function controlCodes(control) {
  return [...directionCodes(control), control.fire];
}
function codeToDirection(code, control) {
  for (const dir of DIR_KEYS) {
    if (control[dir] === code) {
      return dir;
    }
  }
  return null;
}

// ../battle-city/src/engine/systems/input.ts
function getPlayerInput(input, control, tank2) {
  const code = input.lastPressed(directionCodes(control));
  if (code == null) {
    return null;
  }
  const direction = codeToDirection(code, control);
  if (direction == null) {
    return null;
  }
  if (direction !== tank2.direction) {
    return { type: "turn", direction };
  }
  return { type: "forward" };
}
function keyboardController(input, control) {
  return {
    move: (tank2) => getPlayerInput(input, control, tank2),
    fire: () => input.consumeFire(control)
  };
}

// ../battle-city/src/engine/physics/collision.ts
function eagleRect2(eagle) {
  return { x: eagle.x, y: eagle.y, width: BLOCK_SIZE, height: BLOCK_SIZE };
}
function isInFront(other, tank2) {
  switch (tank2.direction) {
    case "left":
      return other.x < tank2.x;
    case "right":
      return other.x > tank2.x;
    case "up":
      return other.y < tank2.y;
    case "down":
      return other.y > tank2.y;
  }
}
function canTankMove(world, tank2, threshold = -0.01) {
  const rect = tank2.rect();
  if (!isInField(rect)) {
    return false;
  }
  const { map } = world;
  if (map.eagle != null && testCollide(eagleRect2(map.eagle), rect, threshold)) {
    return false;
  }
  if (map.collideBrick(rect, threshold)) {
    return false;
  }
  if (map.collideSteel(rect, threshold)) {
    return false;
  }
  if (map.collideRiver(rect, threshold)) {
    return false;
  }
  if (world.restrictedAreas.some((area) => testCollide(area, rect, threshold))) {
    return false;
  }
  for (const other of world.tanks) {
    if (other === tank2 || !other.alive) {
      continue;
    }
    const otherRect = { x: other.rx, y: other.ry, width: BLOCK_SIZE, height: BLOCK_SIZE };
    if (isInFront(otherRect, tank2) && testCollide(otherRect, rect, threshold)) {
      return false;
    }
  }
  return true;
}

// ../battle-city/src/engine/systems/movement.ts
function updateReserved(world, tank2) {
  const { axis } = getDirectionInfo(tank2.direction);
  const coord = tank2[axis];
  const floor = floor8(coord);
  const ceil = ceil8(coord);
  tank2[axis] = floor;
  const canFloor = canTankMove(world, tank2);
  tank2[axis] = ceil;
  const canCeil = canTankMove(world, tank2);
  tank2[axis] = coord;
  let aligned;
  if (!canFloor) {
    aligned = ceil;
  } else if (!canCeil) {
    aligned = floor;
  } else {
    aligned = round8(coord);
  }
  if (axis === "x") {
    tank2.rx = aligned;
    tank2.ry = tank2.y;
  } else {
    tank2.rx = tank2.x;
    tank2.ry = aligned;
  }
}
function applyInput(world, tank2, input, delta) {
  if (input == null) {
    tank2.moving = false;
    return;
  }
  if (input.type === "turn") {
    if (isPerpendicular(input.direction, tank2.direction)) {
      tank2.x = tank2.rx;
      tank2.y = tank2.ry;
    }
    tank2.direction = input.direction;
    return;
  }
  if (tank2.frozenTimeout > 0) {
    return;
  }
  const distance = Math.min(delta * moveSpeed(tank2), input.maxDistance ?? Infinity);
  if (moveForward(world, tank2, distance)) {
    tank2.moving = true;
  }
}
function moveForward(world, tank2, distance) {
  const { axis, delta: sign } = getDirectionInfo(tank2.direction);
  const prev = tank2[axis];
  tank2[axis] = prev + sign * distance;
  if (canTankMove(world, tank2)) {
    updateReserved(world, tank2);
    return true;
  }
  tank2[axis] = prev;
  return false;
}
function applyPlayerMove(world, tank2, input, delta, audio) {
  const onSnow = world.map.isSnowAt(tank2.x + TANK_SIZE / 2, tank2.y + TANK_SIZE / 2);
  let intent = input;
  if (onSnow && (tank2.slide > SNOW_SLIDE_LOCK || tank2.frozenTimeout > 0)) {
    intent = null;
  } else if (onSnow && intent != null && tank2.slide === 0) {
    tank2.slide = SNOW_SLIDE_START;
    audio.play("snow_slide");
  }
  if (intent == null && onSnow && tank2.slide > 0) {
    const step2 = delta * moveSpeed(tank2);
    moveForward(world, tank2, Math.min(step2, tank2.slide));
    tank2.slide = Math.max(0, tank2.slide - step2);
    tank2.moving = false;
    return;
  }
  applyInput(world, tank2, intent, delta);
}

// ../battle-city/src/engine/systems/powerup.ts
function updatePowerUps(powerUps, delta) {
  for (const p2 of powerUps) {
    p2.blinkTimer += delta;
    if (p2.blinkTimer >= frame(8)) {
      p2.blinkTimer -= frame(8);
      p2.visible = !p2.visible;
    }
  }
  let w2 = 0;
  for (let r = 0; r < powerUps.length; r += 1) {
    if (!powerUps[r].dead) {
      powerUps[w2++] = powerUps[r];
    }
  }
  powerUps.length = w2;
}
function quadrantCollisions(map, x, y) {
  const parts = [
    { x: x + 4, y: y + 4, width: 4, height: 4 },
    { x: x + 8, y: y + 4, width: 4, height: 4 },
    { x: x + 4, y: y + 8, width: 4, height: 4 },
    { x: x + 8, y: y + 8, width: 4, height: 4 }
  ];
  const eagleRect3 = map.eagle != null ? { x: map.eagle.x, y: map.eagle.y, width: BLOCK_SIZE, height: BLOCK_SIZE } : null;
  let count = 0;
  for (const part of parts) {
    if (map.brickIndicesIn(part).length > 0 || map.steelIndicesIn(part).length > 0 || map.collideRiver(part, 0) || eagleRect3 != null && testCollide(eagleRect3, part)) {
      count += 1;
    }
  }
  return count;
}
function validPowerUpPositions(map) {
  const positions = [];
  const max = (FIELD_BLOCK_SIZE - 1) * BLOCK_SIZE;
  for (let y = 0; y < max; y += 0.5 * BLOCK_SIZE) {
    for (let x = 0; x < max; x += 0.5 * BLOCK_SIZE) {
      const c = quadrantCollisions(map, x, y);
      if (c >= 1 && c <= 3) {
        positions.push({ x, y });
      }
    }
  }
  return positions;
}
function determinePowerUpName(map, playerTanks, random) {
  if (map.eagle != null) {
    const eagleSpot = getTankSpot(map.eagle);
    const estMap = calculateFireEstimateMap(around(eagleSpot), map);
    const exposed = [...estMap.keys()].some(
      (t) => t !== eagleSpot && getFireResist(estMap.get(t)) === 0
    );
    if (exposed && random() < 0.5) {
      return "shovel";
    }
  }
  if (playerTanks.some((t) => t.level === "basic") && random() < 0.4) {
    return "star";
  }
  const names = ["tank", "star", "grenade", "timer", "helmet", "shovel"];
  return names[Math.floor(random() * names.length)];
}

// ../battle-city/src/engine/snapshot.ts
var round = (v) => Math.round(v * 1e3) / 1e3;
function terrainSnapshot(map) {
  const n = N_MAP.BRICK;
  const size = ITEM_SIZE_MAP.BRICK;
  const rows = [];
  for (let row = 0; row < n; row += 1) {
    let line = "";
    for (let col = 0; col < n; col += 1) {
      const px = col * size;
      const py = row * size;
      const at = (cells, cellSize, cellN) => cells[Math.floor(py / cellSize) * cellN + Math.floor(px / cellSize)];
      if (map.bricks[row * n + col]) line += "#";
      else if (at(map.steels, ITEM_SIZE_MAP.STEEL, N_MAP.STEEL)) line += "@";
      else if (at(map.rivers, ITEM_SIZE_MAP.RIVER, N_MAP.RIVER)) line += "~";
      else if (at(map.snows, ITEM_SIZE_MAP.SNOW, N_MAP.SNOW)) line += ":";
      else if (at(map.forests, ITEM_SIZE_MAP.FOREST, N_MAP.FOREST)) line += "%";
      else line += ".";
    }
    rows.push(line);
  }
  return rows;
}
function tankSnapshot(tank2, intent) {
  return {
    id: tank2.tankId,
    side: tank2.side,
    level: tank2.level,
    color: tank2.color,
    x: round(tank2.x),
    y: round(tank2.y),
    direction: tank2.direction,
    hp: tank2.hp,
    helmet: round(tank2.helmetDuration),
    frozen: round(tank2.frozenTimeout),
    slide: round(tank2.slide),
    withPowerUp: tank2.withPowerUp,
    intent
  };
}
function bulletSnapshot(bullet) {
  return {
    id: bullet.bulletId,
    side: bullet.side,
    tankId: bullet.tankId,
    x: round(bullet.x),
    y: round(bullet.y),
    direction: bullet.direction
  };
}
function powerUpSnapshot(powerUp) {
  return { name: powerUp.name, x: round(powerUp.x), y: round(powerUp.y) };
}

// ../battle-city/src/engine/StatisticsAnimation.ts
var TOTAL_HOLD = 1e3;
var StatisticsAnimation = class {
  view;
  frames = [];
  end;
  elapsed = 0;
  constructor(stageName, killInfo, autopilot) {
    this.view = {
      stageName,
      counts: killInfo.map(() => emptyCounts(-1)),
      showTotal: false,
      autopilot
    };
    let t = 500;
    for (const level of TANK_LEVELS) {
      t += 250;
      const killCount = Math.max(...killInfo.map((k) => k[level]));
      if (killCount === 0) {
        this.frames.push({ at: t, level, values: killInfo.map(() => 0) });
      } else {
        for (let n = 1; n <= killCount; n += 1) {
          this.frames.push({ at: t, level, values: killInfo.map((k) => Math.min(n, k[level])) });
          t += 160;
        }
      }
      t += 200;
    }
    t += 200;
    this.frames.push({ at: t, level: null, values: [] });
    this.end = t + TOTAL_HOLD;
  }
  get done() {
    return this.elapsed >= this.end;
  }
  /** 推进动画；每播放一格回调一次（用于播放 statistics_1 音效） */
  advance(delta, onTick = () => {
  }) {
    this.elapsed += delta;
    while (this.frames.length > 0 && this.frames[0].at <= this.elapsed) {
      const f = this.frames.shift();
      onTick();
      if (f.level == null) {
        this.view.showTotal = true;
      } else {
        f.values.forEach((v, i) => {
          this.view.counts[i][f.level] = v;
        });
      }
    }
  }
};
function emptyCounts(value) {
  return { basic: value, fast: value, power: value, armor: value };
}

// ../battle-city/src/engine/BattleScene.ts
var TANK_UPGRADE = {
  basic: "fast",
  fast: "power",
  power: "armor",
  armor: "armor"
};
var FREEZE_DURATION = 1e3;
var BattleScene = class {
  constructor(map, audio, botGroups, players, stageNumber, options) {
    this.options = options;
    this.map = map;
    this.audio = audio;
    this.remainingBots = [...botGroups];
    this.players = players.map((state) => ({
      state,
      tank: null,
      flicker: null,
      respawnTimer: 0,
      brain: null
    }));
    this.killInfo = players.map(() => emptyCounts(0));
    const multi = players.length > 1;
    this.maxBotsOnField = multi ? MAX_BOT_ON_FIELD.multi : MAX_BOT_ON_FIELD.single;
    this.botSpawnInterval = botSpawnInterval(stageNumber, multi);
    this.stageNumber = stageNumber;
  }
  map;
  tanks = [];
  bullets = [];
  explosions = [];
  powerUps = [];
  scorePopups = [];
  players;
  /** 本关各玩家按等级的击杀数（结算页用，下标与 players 一致） */
  killInfo;
  /** bot 全体冻结的剩余计数（timer 道具），>0 时 bot 不动不开火 */
  botFreezeTicks = 0;
  /** shovel 道具状态机 */
  shovelPhase = "none";
  shovelTimer = 0;
  shovelBlinkToggles = 0;
  shovelSteelShown = false;
  brains = /* @__PURE__ */ new Map();
  /** 各坦克本 tick 的操作，只给快照用 */
  intents = /* @__PURE__ */ new Map();
  audio;
  /** 缓存的 spot 图，地形变动（version 改变）时重建 */
  spotsCache = null;
  spotsVersion = -1;
  /** 待出场的 bot 等级队列 */
  remainingBots;
  /** 已出场 bot 计数（用于道具下标判定） */
  spawnedBotCount = 0;
  /** 阵亡 bot 在爆炸（和得分弹出）播完前仍占着同屏名额，这里记各自的剩余时间 */
  dyingBotTimers = [];
  botFlickers = [];
  maxBotsOnField;
  botSpawnInterval;
  stageNumber;
  /** 距下次允许出生的剩余时间；为 0 时一有空位就出生 */
  botSpawnTimer = 0;
  nextBotSpawnIndex = 0;
  time = 0;
  status = "playing";
  loseReason = null;
  /** 开战：玩家开始出生，第一辆 bot 在下一次 step 立即出生 */
  start() {
    for (const slot of this.players) {
      this.spawnPlayer(slot);
    }
  }
  /** 过关：存活（或正在出生）坦克的等级留到下一关，并移出战场（旧版 reserveTankOnStageEnd） */
  reserveTanks() {
    for (const slot of this.players) {
      const tank2 = slot.tank ?? slot.flicker?.tank;
      if (tank2 != null && tank2.alive) {
        slot.state.reservedTankLevel = tank2.level;
        tank2.alive = false;
      }
      slot.tank = null;
      slot.flicker = null;
    }
    this.cleanupTanks();
  }
  get flickers() {
    const result = [];
    for (const slot of this.players) {
      if (slot.flicker != null) result.push(slot.flicker);
    }
    result.push(...this.botFlickers);
    return result;
  }
  /** 各玩家剩余命数 */
  get lives() {
    return this.players.map((p2) => p2.state.lives);
  }
  /** 该玩家的坦克在场且出生闪烁已结束 */
  controllable(playerIndex) {
    return this.players[playerIndex].tank != null;
  }
  /** 尚未开始出生的 bot 数（HUD 右侧的小坦克图标） */
  get remainingBotCount() {
    return this.remainingBots.length;
  }
  get world() {
    return { map: this.map, tanks: this.tanks, restrictedAreas: this.flickers.map((f) => f.rect()) };
  }
  /** 取（必要时重建）spot 图 */
  get spots() {
    if (this.spotsCache == null || this.spotsVersion !== this.map.version) {
      this.spotsCache = buildSpots(this.map);
      this.spotsVersion = this.map.version;
    }
    return this.spotsCache;
  }
  aliveBotCount() {
    let n = 0;
    for (const t of this.tanks) {
      if (t.alive && t.side === "bot") n += 1;
    }
    return n;
  }
  // region 出生
  spawnPlayer(slot) {
    const { state } = slot;
    let level = "basic";
    if (state.reservedTankLevel != null) {
      level = state.reservedTankLevel;
      state.reservedTankLevel = null;
    } else if (state.lives > 0) {
      state.lives -= 1;
    } else {
      return;
    }
    const tank2 = new Tank({
      side: "player",
      level,
      color: state.color,
      direction: "up",
      x: state.spawnPos.x,
      y: state.spawnPos.y,
      hp: 1,
      helmetDuration: SPAWN_HELMET_DURATION
    });
    slot.flicker = new Flicker(tank2);
    slot.respawnTimer = 0;
    slot.brain = null;
  }
  /** 出生计时只在真正出生时重置：满员时停在 0，一有空位就出生 */
  updateBotSpawn(delta) {
    if (this.botSpawnTimer > 0) {
      this.botSpawnTimer = Math.max(0, this.botSpawnTimer - delta);
      return;
    }
    const inUse = this.aliveBotCount() + this.botFlickers.length + this.dyingBotTimers.length;
    if (this.remainingBots.length === 0 || inUse >= this.maxBotsOnField) {
      return;
    }
    this.spawnBot();
    this.botSpawnTimer = this.botSpawnInterval;
  }
  /** 出生点轮流使用且不检查占用，与已有坦克重叠也照样出生 */
  spawnBot() {
    const x = BOT_SPAWN_X[this.nextBotSpawnIndex];
    this.nextBotSpawnIndex = (this.nextBotSpawnIndex + 1) % BOT_SPAWN_X.length;
    const level = this.remainingBots.shift();
    const withPowerUp = POWER_UP_BOT_INDICES.includes(this.spawnedBotCount);
    if (withPowerUp) {
      this.powerUps.length = 0;
    }
    this.spawnedBotCount += 1;
    const tank2 = new Tank({
      side: "bot",
      level,
      color: "silver",
      direction: "down",
      x,
      y: 0,
      hp: level === "armor" ? 4 : 1,
      withPowerUp
    });
    this.botFlickers.push(new Flicker(tank2, FLICKER_DURATION / BOT_FLICKER_DURATION));
  }
  /** 推进出生闪烁，播完的坦克进入战场 */
  updateFlickers(delta) {
    for (const slot of this.players) {
      const flicker = slot.flicker;
      if (flicker == null) continue;
      flicker.advance(delta);
      if (flicker.done) {
        this.placeTank(flicker.tank);
        slot.tank = flicker.tank;
        slot.flicker = null;
      }
    }
    for (const flicker of this.botFlickers) {
      flicker.advance(delta);
      if (flicker.done) {
        this.placeTank(flicker.tank);
        this.brains.set(flicker.tank.tankId, new BotBrain());
      }
    }
    const pending = this.botFlickers.filter((f) => !f.done);
    this.botFlickers.splice(0, this.botFlickers.length, ...pending);
  }
  placeTank(tank2) {
    tank2.bornAt = this.time;
    this.tanks.push(tank2);
  }
  // endregion
  // region 命中结算
  addScore(slot, amount) {
    const { state } = slot;
    const before = state.score;
    state.score += amount;
    const bonus = Math.floor(state.score / LIFE_BONUS_SCORE) - Math.floor(before / LIFE_BONUS_SCORE);
    if (bonus > 0) {
      state.lives += bonus;
    }
  }
  countKill(slot, level) {
    this.killInfo[this.players.indexOf(slot)][level] += 1;
  }
  playerSlotOfTank(tankId) {
    return this.players.find((p2) => p2.tank != null && p2.tank.tankId === tankId) ?? null;
  }
  killBot(bot, shooterId) {
    bot.alive = false;
    this.explosions.push(new Explosion({ x: bot.x + 8, y: bot.y + 8 }, "big"));
    this.audio.play("explosion_1");
    const score = TANK_KILL_SCORE_MAP[bot.level];
    this.scorePopups.push(new ScorePopup(score, bot.x, bot.y, BIG_EXPLOSION_DURATION));
    const shooter = this.playerSlotOfTank(shooterId);
    if (shooter != null) {
      this.countKill(shooter, bot.level);
      this.addScore(shooter, score);
    }
    this.dyingBotTimers.push(BIG_EXPLOSION_DURATION + SCORE_POPUP_DURATION);
  }
  spawnPowerUp() {
    const playerTanks = this.players.map((p2) => p2.tank).filter((t) => t != null);
    const { random } = this.options;
    const name = determinePowerUpName(this.map, playerTanks, random);
    const positions = validPowerUpPositions(this.map);
    const pos = positions.length > 0 ? positions[Math.floor(random() * positions.length)] : {
      x: Math.floor(random() * 25) / 2 * BLOCK_SIZE,
      y: Math.floor(random() * 25) / 2 * BLOCK_SIZE
    };
    this.powerUps.push(new PowerUp(name, pos.x, pos.y));
    this.audio.play("powerup_appear");
  }
  killPlayer(slot) {
    const tank2 = slot.tank;
    if (tank2 == null) {
      return;
    }
    tank2.alive = false;
    this.explosions.push(new Explosion({ x: tank2.x + 8, y: tank2.y + 8 }, "big"));
    this.audio.play("explosion_1");
    slot.tank = null;
    slot.respawnTimer = BIG_EXPLOSION_DURATION;
  }
  applyHit(hit) {
    const target = hit.target;
    if (!target.alive) {
      return;
    }
    if (hit.bullet.side === "player") {
      if (target.side === "bot") {
        if (target.withPowerUp) {
          target.withPowerUp = false;
          this.spawnPowerUp();
        }
        target.hp -= 1;
        if (target.hp <= 0) {
          this.killBot(target, hit.bullet.tankId);
        }
      } else {
        target.frozenTimeout = FREEZE_DURATION;
      }
    } else {
      const slot = this.players.find((p2) => p2.tank === target);
      if (slot != null) {
        this.killPlayer(slot);
      }
    }
  }
  // endregion
  aiContext() {
    return {
      world: this.world,
      map: this.map,
      tanks: this.tanks,
      bullets: this.bullets,
      powerUps: this.powerUps,
      spots: this.spots,
      random: this.options.random,
      time: this.time,
      stageNumber: this.stageNumber,
      players: this.players.map((slot) => slot.tank),
      pilots: this.players.map((slot) => slot.state.pilot)
    };
  }
  /** 玩家和 bot 共用的执行顺序：移动 → 计时 → 开火。冰面滑行等玩家规则只在 applyPlayerMove 里 */
  drive(tank2, controller, ctx, delta) {
    const move = controller.move(tank2, ctx, delta);
    if (tank2.side === "player") {
      applyPlayerMove(ctx.world, tank2, move, delta, this.audio);
    } else {
      applyInput(ctx.world, tank2, move, delta);
    }
    this.decayTimers(tank2, delta);
    const fire = controller.fire(tank2, ctx, delta);
    fireTank(tank2, fire, delta, this.bullets, this.audio);
    this.intents.set(tank2.tankId, { move, fire });
  }
  playerController(slot, input) {
    if (slot.state.pilot === "human") {
      slot.brain = null;
      return keyboardController(input, slot.state.control);
    }
    slot.brain ??= new TeammateBrain();
    return slot.brain;
  }
  /** 推进一个定步 */
  step(delta, input) {
    const ctx = this.aiContext();
    for (const slot of this.players) {
      const tank2 = slot.tank;
      if (tank2 == null || !tank2.alive) {
        continue;
      }
      this.drive(tank2, this.playerController(slot, input), ctx, delta);
    }
    const botsFrozen = this.botFreezeTicks > 0;
    for (const tank2 of this.tanks) {
      if (tank2.side !== "bot" || !tank2.alive) {
        continue;
      }
      if (botsFrozen) {
        tank2.moving = false;
        this.intents.delete(tank2.tankId);
        continue;
      }
      const brain = this.brains.get(tank2.tankId);
      if (brain != null) {
        this.drive(tank2, brain, ctx, delta);
      }
    }
    const freezeTickCrossed = Math.floor((this.time + delta) / TIMER_FREEZE_TICK) > Math.floor(this.time / TIMER_FREEZE_TICK);
    if (this.botFreezeTicks > 0 && freezeTickCrossed) {
      this.botFreezeTicks -= 1;
    }
    const hits = [];
    const { bullets, map, explosions, audio, tanks } = this;
    for (const tankId of updateBullets(bullets, map, explosions, audio, delta, tanks, hits)) {
      this.brains.get(tankId)?.onBaseHit();
    }
    for (const hit of hits) {
      this.applyHit(hit);
    }
    updateAnimations(this.explosions, delta);
    updateAnimations(this.scorePopups, delta);
    updatePowerUps(this.powerUps, delta);
    this.handlePickup();
    this.updateShovel(delta);
    this.updateFlickers(delta);
    this.updateDyingBots(delta);
    this.updateBotSpawn(delta);
    for (const slot of this.players) {
      if (slot.respawnTimer > 0) {
        slot.respawnTimer -= delta;
        if (slot.respawnTimer <= 0) {
          this.spawnPlayer(slot);
        }
      }
    }
    this.borrowLives(input);
    this.cleanupTanks();
    if (this.status === "playing") {
      this.judge();
    }
    this.time += delta;
  }
  /** 本关状态的纯数据快照，测试断言和调试用 */
  snapshot() {
    return {
      time: round(this.time),
      status: this.status,
      loseReason: this.loseReason,
      remainingBots: this.remainingBots.length,
      botsFrozen: this.botFreezeTicks > 0,
      terrain: terrainSnapshot(this.map),
      eagle: this.map.eagle == null ? null : { x: this.map.eagle.x, y: this.map.eagle.y, broken: this.map.eagleBroken },
      slots: this.players.map((slot) => ({
        tankId: slot.tank?.tankId ?? null,
        state: slot.tank != null ? "alive" : slot.flicker != null ? "spawning" : slot.respawnTimer > 0 ? "respawning" : "out"
      })),
      tanks: this.tanks.map((t) => tankSnapshot(t, this.intents.get(t.tankId) ?? null)),
      spawning: this.flickers.map((f) => ({ side: f.tank.side, x: f.x, y: f.y })),
      bullets: this.bullets.map(bulletSnapshot),
      powerUps: this.powerUps.map(powerUpSnapshot)
    };
  }
  // region 道具拾取与效果
  handlePickup() {
    for (const p2 of this.powerUps) {
      if (p2.dead) {
        continue;
      }
      for (const slot of this.players) {
        const tank2 = slot.tank;
        if (tank2 == null || !tank2.alive) {
          continue;
        }
        if (testCollide(p2.rect(), tank2.rect())) {
          p2.dead = true;
          this.audio.play("powerup_pick");
          this.addScore(slot, POWER_UP_SCORE);
          this.scorePopups.push(new ScorePopup(POWER_UP_SCORE, p2.x, p2.y));
          this.applyPowerUp(p2.name, slot, tank2);
          break;
        }
      }
    }
  }
  applyPowerUp(name, slot, tank2) {
    switch (name) {
      case "tank":
        slot.state.lives += 1;
        break;
      case "star":
        if (tank2.level === "armor") {
          this.addScore(slot, STAR_ARMOR_SCORE);
        } else {
          tank2.level = TANK_UPGRADE[tank2.level];
        }
        break;
      case "grenade":
        for (const t of this.tanks) {
          if (t.side === "bot" && t.alive) {
            t.alive = false;
            this.countKill(slot, t.level);
            this.explosions.push(new Explosion({ x: t.x + 8, y: t.y + 8 }, "big"));
            this.dyingBotTimers.push(BIG_EXPLOSION_DURATION);
          }
        }
        this.audio.play("explosion_1");
        break;
      case "timer":
        this.botFreezeTicks = TIMER_FREEZE_TICKS;
        break;
      case "helmet":
        tank2.helmetDuration = HELMET_POWERUP_DURATION;
        break;
      case "shovel":
        this.startShovel();
        break;
    }
  }
  shovelExcludes() {
    const excludes = [];
    if (this.map.eagle != null) {
      excludes.push({
        x: this.map.eagle.x,
        y: this.map.eagle.y,
        width: BLOCK_SIZE,
        height: BLOCK_SIZE
      });
    }
    for (const t of this.tanks) {
      if (t.alive) {
        excludes.push(t.rect());
      }
    }
    return excludes;
  }
  startShovel() {
    this.map.shovelConvert("steel", this.shovelExcludes());
    this.shovelPhase = "steel";
    this.shovelTimer = SHOVEL_STEEL_DURATION;
    this.shovelSteelShown = true;
    this.shovelBlinkToggles = 0;
  }
  updateShovel(delta) {
    if (this.shovelPhase === "none") {
      return;
    }
    this.shovelTimer -= delta;
    if (this.shovelTimer > 0) {
      return;
    }
    if (this.shovelPhase === "steel") {
      this.shovelPhase = "blink";
      this.shovelTimer = SHOVEL_BLINK_INTERVAL;
      return;
    }
    this.shovelSteelShown = !this.shovelSteelShown;
    this.map.shovelConvert(this.shovelSteelShown ? "steel" : "brick", this.shovelExcludes());
    this.shovelBlinkToggles += 1;
    this.shovelTimer = SHOVEL_BLINK_INTERVAL;
    if (this.shovelBlinkToggles >= SHOVEL_BLINK_TIMES * 2) {
      this.map.shovelConvert("brick", this.shovelExcludes());
      this.shovelPhase = "none";
    }
  }
  // endregion
  /** 递减坦克的头盔/冻结计时，并处理冻结闪烁 */
  decayTimers(tank2, delta) {
    if (tank2.helmetDuration > 0) {
      tank2.helmetDuration = Math.max(0, tank2.helmetDuration - delta);
    }
    if (tank2.frozenTimeout > 0) {
      tank2.frozenTimeout = Math.max(0, tank2.frozenTimeout - delta);
      tank2.visible = Math.floor(this.time / 150) % 2 === 0;
      if (tank2.frozenTimeout === 0) {
        tank2.visible = true;
      }
    } else {
      tank2.visible = true;
    }
  }
  /** 各玩家此刻能否按开火键向队友借命，界面据此显示提示 */
  get canBorrowLife() {
    return this.players.map((slot) => this.lenderOf(slot) != null);
  }
  /** 不在场、没命的玩家可以向还有命的队友借一条 */
  lenderOf(slot) {
    if (slot.tank != null || slot.flicker != null || slot.state.lives > 0) {
      return null;
    }
    return this.players.find((p2) => p2 !== slot && p2.state.lives > 0) ?? null;
  }
  /** 双人模式：没命的玩家按开火键向队友借一条命（旧版 borrowLifeWatcher） */
  borrowLives(input) {
    for (const slot of this.players) {
      const lender = this.lenderOf(slot);
      if (lender != null && input.firePressed(slot.state.control)) {
        lender.state.lives -= 1;
        slot.state.lives += 1;
        this.spawnPlayer(slot);
      }
    }
  }
  updateDyingBots(delta) {
    for (let i = this.dyingBotTimers.length - 1; i >= 0; i -= 1) {
      this.dyingBotTimers[i] -= delta;
      if (this.dyingBotTimers[i] <= 0) {
        this.dyingBotTimers.splice(i, 1);
      }
    }
  }
  cleanupTanks() {
    let w2 = 0;
    for (let r = 0; r < this.tanks.length; r += 1) {
      const t = this.tanks[r];
      if (t.alive) {
        this.tanks[w2++] = t;
      } else {
        this.brains.delete(t.tankId);
        this.intents.delete(t.tankId);
      }
    }
    this.tanks.length = w2;
  }
  judge() {
    if (this.map.eagleBroken) {
      this.status = "lost";
      this.loseReason = "eagle";
      return;
    }
    const allPlayersOut = this.players.every(
      (p2) => p2.tank == null && p2.flicker == null && p2.state.lives <= 0 && p2.respawnTimer <= 0
    );
    if (this.players.length > 0 && allPlayersOut) {
      this.status = "lost";
      this.loseReason = "dead";
      return;
    }
    if (this.remainingBots.length === 0 && this.botFlickers.length === 0 && this.aliveBotCount() === 0) {
      this.status = "won";
    }
  }
};

// ../battle-city/src/engine/map/parseStage.ts
function parseBrickBits(str) {
  if (str.length === 1) {
    const short = parseInt(str, 16);
    let long = 0;
    if (1 & short) long += 61440;
    if (2 & short) long += 3840;
    if (4 & short) long += 240;
    if (8 & short) long += 15;
    return long;
  } else if (str.length === 4) {
    return parseInt(str, 16);
  }
  throw new Error(`Invalid brick hex: ${str}`);
}
function fillBrick(bricks, row, col, bits) {
  const brickRow = 4 * row;
  const brickCol = 4 * col;
  const N2 = N_MAP.BRICK;
  const set = (r, c) => {
    bricks[r * N2 + c] = true;
  };
  const part0 = bits >> 12 & 15;
  part0 & 1 && set(brickRow, brickCol);
  part0 & 2 && set(brickRow, brickCol + 1);
  part0 & 4 && set(brickRow + 1, brickCol);
  part0 & 8 && set(brickRow + 1, brickCol + 1);
  const part1 = bits >> 8 & 15;
  part1 & 1 && set(brickRow, brickCol + 2);
  part1 & 2 && set(brickRow, brickCol + 3);
  part1 & 4 && set(brickRow + 1, brickCol + 2);
  part1 & 8 && set(brickRow + 1, brickCol + 3);
  const part2 = bits >> 4 & 15;
  part2 & 1 && set(brickRow + 2, brickCol);
  part2 & 2 && set(brickRow + 2, brickCol + 1);
  part2 & 4 && set(brickRow + 3, brickCol);
  part2 & 8 && set(brickRow + 3, brickCol + 1);
  const part3 = bits >> 0 & 15;
  part3 & 1 && set(brickRow + 2, brickCol + 2);
  part3 & 2 && set(brickRow + 2, brickCol + 3);
  part3 & 4 && set(brickRow + 3, brickCol + 2);
  part3 & 8 && set(brickRow + 3, brickCol + 3);
}
function fillSteel(steels, row, col, bits) {
  const N2 = N_MAP.STEEL;
  if (bits & 1) steels[2 * row * N2 + 2 * col] = true;
  if (bits & 2) steels[2 * row * N2 + 2 * col + 1] = true;
  if (bits & 4) steels[(2 * row + 1) * N2 + 2 * col] = true;
  if (bits & 8) steels[(2 * row + 1) * N2 + 2 * col + 1] = true;
}
function parseStageMap(map) {
  const bricks = new Array(N_MAP.BRICK ** 2).fill(false);
  const steels = new Array(N_MAP.STEEL ** 2).fill(false);
  const rivers = new Array(N_MAP.RIVER ** 2).fill(false);
  const snows = new Array(N_MAP.SNOW ** 2).fill(false);
  const forests = new Array(N_MAP.FOREST ** 2).fill(false);
  let eagle = null;
  for (let row = 0; row < FIELD_BLOCK_SIZE; row += 1) {
    const line = map[row].toLowerCase().trim().split(/ +/);
    for (let col = 0; col < FIELD_BLOCK_SIZE; col += 1) {
      const item = line[col].trim();
      const type = item[0];
      if (type === "b") {
        fillBrick(bricks, row, col, parseBrickBits(item.substring(1)));
      } else if (type === "t") {
        fillSteel(steels, row, col, parseInt(item[1], 16));
      } else if (type === "r") {
        rivers[row * FIELD_BLOCK_SIZE + col] = true;
      } else if (type === "s") {
        snows[row * FIELD_BLOCK_SIZE + col] = true;
      } else if (type === "f") {
        forests[row * FIELD_BLOCK_SIZE + col] = true;
      } else if (type === "e") {
        if (eagle != null) {
          throw new Error("Eagle appears more than once");
        }
        eagle = { x: col * BLOCK_SIZE, y: row * BLOCK_SIZE };
      } else if (type !== "x") {
        throw new Error(`Invalid map item at row:${row} col:${col} -> "${item}"`);
      }
    }
  }
  return { bricks, steels, rivers, snows, forests, eagle };
}
var MAX_GROUP_COUNT = 99;
function parseStageBots(bots) {
  return bots.map((descriptor) => {
    const [countStr, level] = descriptor.split("*").map((s) => s.trim());
    const count = Number(countStr);
    if (!Number.isInteger(count) || count < 0 || count > MAX_GROUP_COUNT) {
      throw new Error(`Invalid bot count in "${descriptor}"`);
    }
    if (!["basic", "fast", "power", "armor"].includes(level)) {
      throw new Error(`Invalid tank level in "${descriptor}"`);
    }
    return { tankLevel: level, count };
  });
}
function expandBots(groups) {
  const queue = [];
  for (const g of groups) {
    for (let i = 0; i < g.count; i += 1) {
      queue.push(g.tankLevel);
    }
  }
  return queue;
}
function parseStage(raw) {
  return {
    name: raw.name,
    difficulty: raw.difficulty,
    ...parseStageMap(raw.map),
    bots: parseStageBots(raw.bots)
  };
}

// ../battle-city/src/engine/map/TerrainMap.ts
var TerrainMap = class _TerrainMap {
  bricks;
  steels;
  rivers;
  snows;
  forests;
  eagle;
  /** 老鹰是否已被摧毁 */
  eagleBroken = false;
  /** 地形（brick/steel）变动版本号，渲染层据此决定是否重烘焙 */
  version = 0;
  constructor(parsed) {
    this.bricks = parsed.bricks;
    this.steels = parsed.steels;
    this.rivers = parsed.rivers;
    this.snows = parsed.snows;
    this.forests = parsed.forests;
    this.eagle = parsed.eagle;
  }
  static fromRaw(raw) {
    return new _TerrainMap(parseStage(raw));
  }
  /** 遍历某类地形所有被点亮的子格，回调拿到像素坐标 */
  forEachCell(cells, n, size, fn) {
    for (let i = 0; i < cells.length; i += 1) {
      if (cells[i]) {
        const row = Math.floor(i / n);
        const col = i % n;
        fn(col * size, row * size, i);
      }
    }
  }
  forEachBrick(fn) {
    this.forEachCell(this.bricks, N_MAP.BRICK, ITEM_SIZE_MAP.BRICK, fn);
  }
  forEachSteel(fn) {
    this.forEachCell(this.steels, N_MAP.STEEL, ITEM_SIZE_MAP.STEEL, fn);
  }
  forEachRiver(fn) {
    this.forEachCell(this.rivers, N_MAP.RIVER, ITEM_SIZE_MAP.RIVER, fn);
  }
  forEachSnow(fn) {
    this.forEachCell(this.snows, N_MAP.SNOW, ITEM_SIZE_MAP.SNOW, fn);
  }
  /** 像素坐标所在的 16×16 格是否为雪地（冰面）；越界返回 false */
  isSnowAt(px, py) {
    const size = ITEM_SIZE_MAP.SNOW;
    const col = Math.floor(px / size);
    const row = Math.floor(py / size);
    if (col < 0 || col >= N_MAP.SNOW || row < 0 || row >= N_MAP.SNOW) return false;
    return this.snows[row * N_MAP.SNOW + col];
  }
  forEachForest(fn) {
    this.forEachCell(this.forests, N_MAP.FOREST, ITEM_SIZE_MAP.FOREST, fn);
  }
  /**
   * 判断 rect 是否与某类地形的任一被点亮子格碰撞。
   * 只遍历 rect 覆盖范围内的子格（按 index 区间），而非全图扫描。
   */
  collideCells(cells, n, size, rect, threshold) {
    const col1 = Math.max(0, Math.floor(rect.x / size));
    const col2 = Math.min(n - 1, Math.floor((rect.x + rect.width) / size));
    const row1 = Math.max(0, Math.floor(rect.y / size));
    const row2 = Math.min(n - 1, Math.floor((rect.y + rect.height) / size));
    for (let row = row1; row <= row2; row += 1) {
      for (let col = col1; col <= col2; col += 1) {
        if (cells[row * n + col]) {
          const cell = { x: col * size, y: row * size, width: size, height: size };
          if (testCollide(cell, rect, threshold)) {
            return true;
          }
        }
      }
    }
    return false;
  }
  /** rect 是否撞上砖块（可被破坏） */
  collideBrick(rect, threshold) {
    return this.collideCells(this.bricks, N_MAP.BRICK, ITEM_SIZE_MAP.BRICK, rect, threshold);
  }
  /** rect 是否撞上钢块 */
  collideSteel(rect, threshold) {
    return this.collideCells(this.steels, N_MAP.STEEL, ITEM_SIZE_MAP.STEEL, rect, threshold);
  }
  /** rect 是否撞上河流（坦克不可通行，子弹可飞过） */
  collideRiver(rect, threshold) {
    return this.collideCells(this.rivers, N_MAP.RIVER, ITEM_SIZE_MAP.RIVER, rect, threshold);
  }
  /** 收集 rect 覆盖范围内、被点亮的子格索引 */
  collectIndices(cells, n, size, rect) {
    const result = [];
    const col1 = Math.max(0, Math.floor(rect.x / size));
    const col2 = Math.min(n - 1, Math.floor((rect.x + rect.width) / size));
    const row1 = Math.max(0, Math.floor(rect.y / size));
    const row2 = Math.min(n - 1, Math.floor((rect.y + rect.height) / size));
    for (let row = row1; row <= row2; row += 1) {
      for (let col = col1; col <= col2; col += 1) {
        const t = row * n + col;
        if (cells[t]) {
          result.push(t);
        }
      }
    }
    return result;
  }
  /** rect 内被点亮的砖块子格索引 */
  brickIndicesIn(rect) {
    return this.collectIndices(this.bricks, N_MAP.BRICK, ITEM_SIZE_MAP.BRICK, rect);
  }
  /** rect 内被点亮的钢块子格索引 */
  steelIndicesIn(rect) {
    return this.collectIndices(this.steels, N_MAP.STEEL, ITEM_SIZE_MAP.STEEL, rect);
  }
  /** 砖块子格索引对应的像素矩形 */
  brickRectAt(t) {
    const size = ITEM_SIZE_MAP.BRICK;
    const n = N_MAP.BRICK;
    return { x: t % n * size, y: Math.floor(t / n) * size, width: size, height: size };
  }
  /** 钢块子格索引对应的像素矩形 */
  steelRectAt(t) {
    const size = ITEM_SIZE_MAP.STEEL;
    const n = N_MAP.STEEL;
    return { x: t % n * size, y: Math.floor(t / n) * size, width: size, height: size };
  }
  /** 移除若干砖块子格，有变动则 bump version */
  removeBricks(indices) {
    let changed = false;
    for (const t of indices) {
      if (this.bricks[t]) {
        this.bricks[t] = false;
        changed = true;
      }
    }
    if (changed) {
      this.version += 1;
    }
  }
  /** 移除若干钢块子格，有变动则 bump version */
  removeSteels(indices) {
    let changed = false;
    for (const t of indices) {
      if (this.steels[t]) {
        this.steels[t] = false;
        changed = true;
      }
    }
    if (changed) {
      this.version += 1;
    }
  }
  /** 摧毁老鹰 */
  destroyEagle() {
    this.eagleBroken = true;
  }
  /** 收集 rect 覆盖范围内的全部子格索引（不论是否点亮） */
  rangeIndices(n, size, rect) {
    const result = [];
    const col1 = Math.max(0, Math.floor(rect.x / size));
    const col2 = Math.min(n - 1, Math.floor((rect.x + rect.width) / size));
    const row1 = Math.max(0, Math.floor(rect.y / size));
    const row2 = Math.min(n - 1, Math.floor((rect.y + rect.height) / size));
    for (let row = row1; row <= row2; row += 1) {
      for (let col = col1; col <= col2; col += 1) {
        result.push(row * n + col);
      }
    }
    return result;
  }
  cellOverlaps(rectOfCell, excludes) {
    return excludes.some((e2) => testCollide(e2, rectOfCell, -0.1));
  }
  /**
   * shovel 道具：把老鹰四周的墙变为钢（mode='steel'）或砖（mode='brick'）。
   * excludes 为不应被墙覆盖的区域（老鹰本体、坦克）。
   */
  shovelConvert(mode, excludes) {
    if (this.eagle == null) {
      return;
    }
    const box3 = { x: this.eagle.x - 8, y: this.eagle.y - 8, width: 31, height: 31 };
    if (mode === "steel") {
      for (const t of this.rangeIndices(N_MAP.STEEL, ITEM_SIZE_MAP.STEEL, box3)) {
        if (!this.cellOverlaps(this.steelRectAt(t), excludes)) {
          this.steels[t] = true;
        }
      }
      for (const t of this.rangeIndices(N_MAP.BRICK, ITEM_SIZE_MAP.BRICK, box3)) {
        this.bricks[t] = false;
      }
    } else {
      for (const t of this.rangeIndices(N_MAP.BRICK, ITEM_SIZE_MAP.BRICK, box3)) {
        if (!this.cellOverlaps(this.brickRectAt(t), excludes)) {
          this.bricks[t] = true;
        }
      }
      for (const t of this.rangeIndices(N_MAP.STEEL, ITEM_SIZE_MAP.STEEL, box3)) {
        this.steels[t] = false;
      }
    }
    this.version += 1;
  }
};

// ../battle-city/src/engine/GameSession.ts
var CURTAIN_CLOSE = frame(30);
var MAP_LOAD_AT = CURTAIN_CLOSE + frame(20);
var CURTAIN_OPEN_AT = MAP_LOAD_AT + frame(20);
var ENTER_END = CURTAIN_OPEN_AT + frame(30);
var WON_DELAY = 4e3;
var DEAD_DELAY = 3e3;
var GAMEOVER_RISE_DURATION = 2e3;
var GAMEOVER_END = GAMEOVER_RISE_DURATION + 3e3;
var GameSession = class {
  constructor(stages, startStageIndex, playerConfigs, audio, options) {
    this.stages = stages;
    this.audio = audio;
    this.options = options;
    this.stageIndex = startStageIndex;
    this.players = playerConfigs.map((config) => ({
      ...config,
      lives: INITIAL_LIVES,
      score: 0,
      reservedTankLevel: null,
      pilot: "human",
      idleTime: 0,
      touchedThisStage: false
    }));
  }
  players;
  phase = "enter";
  /** 当前阶段已经历的逻辑时间（ms） */
  phaseTime = 0;
  stageIndex;
  /** 首关地图载入之前为 null */
  scene = null;
  statisticsAnimation = null;
  /** 出结果后到进入结算的剩余等待；null 表示本关尚未出结果 */
  endingTimer = null;
  /** 本关胜负确定那一刻各玩家是否为托管，结算页和结束页据此标注 CPU；胜负未定时为 null */
  stageEndAutopilot = null;
  get stage() {
    return this.stages[this.stageIndex];
  }
  /** 入场幕布闭合程度：0 完全打开，1 完全遮住战场 */
  /** 结算页的当前画面；不在结算阶段时为 null */
  get statistics() {
    return this.statisticsAnimation?.view ?? null;
  }
  get curtain() {
    if (this.phase !== "enter") {
      return 0;
    }
    if (this.phaseTime < CURTAIN_CLOSE) {
      return this.phaseTime / CURTAIN_CLOSE;
    }
    if (this.phaseTime < CURTAIN_OPEN_AT) {
      return 1;
    }
    return 1 - Math.min(1, (this.phaseTime - CURTAIN_OPEN_AT) / (ENTER_END - CURTAIN_OPEN_AT));
  }
  /** HUD 只在对战阶段显示（旧版 showHud / hideHud） */
  get hudVisible() {
    return this.phase === "playing";
  }
  /** GAME OVER 字样上升进度 0~1 */
  get gameoverProgress() {
    return this.phase === "gameover" ? Math.min(1, this.phaseTime / GAMEOVER_RISE_DURATION) : 0;
  }
  /** 打完了全部关卡 */
  cleared = false;
  get scores() {
    return this.players.map((p2) => p2.score);
  }
  /** 对局状态的纯数据快照，可直接 JSON 序列化；配合 textView 画成文本 */
  snapshot() {
    return {
      phase: this.phase,
      phaseTime: round(this.phaseTime),
      stageIndex: this.stageIndex,
      stageName: this.stage.name,
      cleared: this.cleared,
      stageEndAutopilot: this.stageEndAutopilot,
      players: this.players.map((p2) => ({
        lives: p2.lives,
        score: p2.score,
        pilot: p2.pilot,
        idleTime: round(p2.idleTime),
        reservedTankLevel: p2.reservedTankLevel
      })),
      scene: this.scene?.snapshot() ?? null
    };
  }
  step(delta, input) {
    this.phaseTime += delta;
    this.updatePilots(delta, input);
    switch (this.phase) {
      case "enter":
        this.stepEnter(delta);
        break;
      case "playing":
        this.stepPlaying(delta, input);
        break;
      case "statistics":
        this.stepStatistics(delta);
        break;
      case "gameover":
        this.scene?.step(delta, input);
        if (this.phaseTime >= GAMEOVER_END) {
          this.enterPhase("ended");
        }
        break;
      case "ended":
        break;
    }
  }
  /**
   * 任一阶段按了自己的绑定键就交还（包括结算页、入场幕布，这时按键只作为信号）；
   * 只有对战中、胜负未定、坦克可以操作时才累计空闲，阵亡等待时暂停不清零
   */
  updatePilots(delta, input) {
    if (!this.options.autopilot || this.phase === "ended") {
      return;
    }
    const scene = this.scene;
    const counting = this.phase === "playing" && scene != null && scene.status === "playing";
    this.players.forEach((player, i) => {
      if (input.touched(player.control) || input.held(player.control)) {
        player.pilot = "human";
        player.idleTime = 0;
        if (this.phase === "playing") {
          player.touchedThisStage = true;
        }
        return;
      }
      if (player.pilot === "autopilot" || !counting || !scene.controllable(i)) {
        return;
      }
      player.idleTime += delta;
      const limit = player.touchedThisStage ? AUTOPILOT_IDLE : AUTOPILOT_START;
      if (player.idleTime >= limit) {
        player.pilot = "autopilot";
      }
    });
  }
  enterPhase(phase) {
    this.phase = phase;
    this.phaseTime = 0;
  }
  stepEnter(delta) {
    const prev = this.phaseTime - delta;
    if (prev < MAP_LOAD_AT && this.phaseTime >= MAP_LOAD_AT) {
      this.audio.play("stage_start");
      this.loadStage();
    }
    if (this.phaseTime >= ENTER_END) {
      this.endingTimer = null;
      this.stageEndAutopilot = null;
      for (const player of this.players) {
        player.idleTime = 0;
        player.touchedThisStage = false;
      }
      this.scene.start();
      this.enterPhase("playing");
    }
  }
  loadStage() {
    const raw = this.stage;
    this.scene = new BattleScene(
      TerrainMap.fromRaw(raw),
      this.audio,
      expandBots(parseStage(raw).bots),
      this.players,
      this.stageIndex + 1,
      this.options
    );
  }
  stepPlaying(delta, input) {
    const scene = this.scene;
    scene.step(delta, input);
    if (this.endingTimer == null) {
      if (scene.status !== "playing") {
        this.stageEndAutopilot = this.players.map((p2) => p2.pilot === "autopilot");
      }
      if (scene.status === "won") {
        this.endingTimer = WON_DELAY;
      } else if (scene.status === "lost") {
        if (scene.loseReason === "eagle") {
          this.startGameover();
          return;
        }
        this.endingTimer = DEAD_DELAY;
      }
      return;
    }
    this.endingTimer -= delta;
    if (this.endingTimer <= 0) {
      this.startStatistics(scene);
    }
  }
  startStatistics(scene) {
    this.statisticsAnimation = new StatisticsAnimation(
      this.stage.name,
      scene.killInfo,
      this.stageEndAutopilot
    );
    this.enterPhase("statistics");
  }
  stepStatistics(delta) {
    const animation = this.statisticsAnimation;
    animation.advance(delta, () => this.audio.play("statistics_1"));
    if (!animation.done) {
      return;
    }
    this.statisticsAnimation = null;
    const scene = this.scene;
    if (scene.status === "won") {
      scene.reserveTanks();
      if (this.stageIndex + 1 < this.stages.length) {
        this.stageIndex += 1;
        this.enterPhase("enter");
        return;
      }
      this.cleared = true;
      this.enterPhase("ended");
      return;
    }
    this.startGameover();
  }
  startGameover() {
    this.audio.play("game_over");
    this.enterPhase("gameover");
  }
};

// ../results/2026-11-06-search-players/tools/clonable_random.ts
function seededRandom(seed2) {
  const f = (() => {
    f.state = f.state + 1831565813 >>> 0;
    let t = f.state;
    t = Math.imul(t ^ t >>> 15, t | 1);
    t ^= t + Math.imul(t ^ t >>> 7, t | 61);
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  });
  f.state = seed2 >>> 0;
  return f;
}

// ../battle-city/src/engine/textView.ts
var CELLS = 26;
var ARROW = { up: "^", down: "v", left: "<", right: ">" };
var BOT_CHAR = { basic: "b", fast: "f", power: "p", armor: "a" };
function textView(snapshot) {
  const scene = snapshot.scene;
  const lines = [
    `stage ${snapshot.stageName} \xB7 ${snapshot.phase} ${seconds(snapshot.phaseTime)}` + (scene == null ? "" : ` \xB7 ${scene.status} \xB7 bots waiting ${scene.remainingBots}`)
  ];
  snapshot.players.forEach((player, i) => {
    const tankId = scene?.slots[i].tankId;
    const tank2 = scene?.tanks.find((t) => t.id === tankId);
    const where = tank2 != null ? describeTank(tank2) : scene?.slots[i].state ?? "-";
    lines.push(`P${i + 1} lives ${player.lives} score ${player.score} ${player.pilot} \xB7 ${where}`);
  });
  if (scene != null) {
    lines.push(...drawField(scene));
  }
  return lines.join("\n");
}
function seconds(ms) {
  return `${(ms / 1e3).toFixed(1)}s`;
}
function describeTank(tank2) {
  return `(${tank2.x},${tank2.y}) ${tank2.direction} \xB7 ${describeIntent(tank2.intent)}`;
}
function describeIntent(intent) {
  if (intent == null) return "no intent";
  let move = "stop";
  if (intent.move?.type === "turn") move = `turn ${intent.move.direction}`;
  if (intent.move?.type === "forward") move = "forward";
  return intent.fire ? `${move} + fire` : move;
}
function drawField(scene) {
  const grid = [];
  for (let row = 0; row < CELLS; row += 1) {
    grid.push([]);
    for (let col = 0; col < CELLS; col += 1) {
      const quarter = [
        scene.terrain[2 * row][2 * col],
        scene.terrain[2 * row][2 * col + 1],
        scene.terrain[2 * row + 1][2 * col],
        scene.terrain[2 * row + 1][2 * col + 1]
      ];
      const bricks = quarter.filter((c) => c === "#").length;
      grid[row].push(bricks === 4 ? "#" : bricks > 0 ? "+" : quarter[0]);
    }
  }
  const put = (x, y, chars) => {
    const row = Math.round(y / 8);
    const col = Math.round(x / 8);
    const cells = [chars[0], chars[1], chars[2], chars[3]];
    cells.forEach((ch, i) => {
      const r = row + (i >> 1);
      const c = col + (i & 1);
      if (r < CELLS && c < CELLS) grid[r][c] = ch;
    });
  };
  if (scene.eagle != null) {
    put(scene.eagle.x, scene.eagle.y, scene.eagle.broken ? "XXXX" : "EEEE");
  }
  for (const p2 of scene.powerUps) put(p2.x, p2.y, "????");
  for (const s of scene.spawning) put(s.x, s.y, "oooo");
  for (const tank2 of scene.tanks) {
    const slot = scene.slots.findIndex((s) => s.tankId === tank2.id);
    const ch = tank2.side === "bot" ? BOT_CHAR[tank2.level] : String(slot + 1);
    put(tank2.x, tank2.y, `${ch}${ARROW[tank2.direction]}${ch}${ch}`);
  }
  for (const b of scene.bullets) {
    const row = Math.floor((b.y + 1) / 8);
    const col = Math.floor((b.x + 1) / 8);
    if (row >= 0 && row < CELLS && col >= 0 && col < CELLS) grid[row][col] = "*";
  }
  return grid.map((row) => row.join(""));
}

// ../battle-city/src/input/InputManager.ts
var InputManager = class {
  down = /* @__PURE__ */ new Set();
  /** 当前仍按住的键，按最早→最新的顺序 */
  order = [];
  /** 自上次 consume 以来新按下的开火键（边沿） */
  firePressedSince = /* @__PURE__ */ new Set();
  /** releaseAll 时仍按着的键：松开之前都不算按下，自动重复的 keydown 也忽略 */
  suppressed = /* @__PURE__ */ new Set();
  /** 自上个 tick 起按过的键，含自动重复和被 suppress 的键；只用来判断玩家在不在场 */
  touchedSince = /* @__PURE__ */ new Set();
  /** 需要 preventDefault 的键：实际绑定的键位（空格、Tab 等有默认行为），外加方向键和 / */
  handledCodes;
  constructor(controls = []) {
    this.handledCodes = /* @__PURE__ */ new Set([...ALWAYS_HANDLED, ...controls.flatMap(controlCodes)]);
  }
  onKeyDown = (e2) => {
    this.keyDown(e2.code);
    if (this.handledCodes.has(e2.code)) {
      e2.preventDefault();
    }
  };
  onKeyUp = (e2) => {
    this.keyUp(e2.code);
    if (this.handledCodes.has(e2.code)) {
      e2.preventDefault();
    }
  };
  /** 按下一个键；DOM 事件走这里，无头运行（测试、回放）时直接调用。自动重复同样调用 */
  keyDown(code) {
    this.touchedSince.add(code);
    if (!this.down.has(code) && !this.suppressed.has(code)) {
      this.down.add(code);
      this.order.push(code);
      this.firePressedSince.add(code);
    }
  }
  keyUp(code) {
    this.down.delete(code);
    this.suppressed.delete(code);
    this.order = this.order.filter((c) => c !== code);
  }
  /** 切到别的窗口后松开的键收不到 keyup，失焦时当作全部松开 */
  onBlur = () => this.clear();
  attach(target = document) {
    target.addEventListener("keydown", this.onKeyDown);
    target.addEventListener("keyup", this.onKeyUp);
    window.addEventListener("blur", this.onBlur);
  }
  detach(target = document) {
    target.removeEventListener("keydown", this.onKeyDown);
    target.removeEventListener("keyup", this.onKeyUp);
    window.removeEventListener("blur", this.onBlur);
    this.clear();
  }
  /** 清空全部输入状态，包括 suppressed：不像 releaseAll 那样等 keyup，因为 keyup 可能永远不来 */
  clear() {
    this.down.clear();
    this.order = [];
    this.firePressedSince.clear();
    this.suppressed.clear();
    this.touchedSince.clear();
  }
  /** 把当前按着的键都视为已松开，需要重新按下才生效 */
  releaseAll() {
    for (const code of this.down) {
      this.suppressed.add(code);
    }
    this.down.clear();
    this.order = [];
    this.firePressedSince.clear();
    this.touchedSince.clear();
  }
  isDown(code) {
    return this.down.has(code);
  }
  /** 在 codes 中，当前仍按住且最近被按下的那个；都没按返回 null */
  lastPressed(codes) {
    for (let i = this.order.length - 1; i >= 0; i -= 1) {
      if (codes.includes(this.order[i])) {
        return this.order[i];
      }
    }
    return null;
  }
  /** 该玩家在本 tick 是否触发开火（持续按住 或 本 tick 内新按下） */
  consumeFire(control) {
    const held2 = this.down.has(control.fire);
    const edge = this.firePressedSince.has(control.fire);
    return held2 || edge;
  }
  /** 该玩家的开火键是否在本 tick 内新按下（不含持续按住） */
  firePressed(control) {
    return this.firePressedSince.has(control.fire);
  }
  /** 自上个 tick 起该玩家有没有按过任一绑定键 */
  touched(control) {
    return controlCodes(control).some((code) => this.touchedSince.has(code));
  }
  /** 该玩家是否有绑定键正按着，含 releaseAll 之后还没松开的 */
  held(control) {
    return controlCodes(control).some((code) => this.down.has(code) || this.suppressed.has(code));
  }
  /** 在每个逻辑 tick 末尾清空边沿标记 */
  endTick() {
    this.firePressedSince.clear();
    this.touchedSince.clear();
  }
};
var ALWAYS_HANDLED = ["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", "Slash"];

// src/facts.ts
var tank = (side, level) => ({ side, level });
var byLevel = (f) => Object.fromEntries(TANK_LEVELS.map((level) => [level, f(level)]));
function enemyFireRange(target, side = 0) {
  const bot = { x: 0, y: 0, direction: "down" };
  const open = { type: "border", length: Infinity };
  const fires = (distance) => {
    const at = new RelativePosition(bot, { x: side, y: distance });
    const env2 = {
      eagle: target === "eagle" ? at : null,
      nearestPlayer: target === "player" ? at : null,
      barrier: { up: open, down: open, left: open, right: open }
    };
    return determineFire(bot, env2, () => 0.3);
  };
  let range = 0;
  while (range < 1e3 && fires(range + 1)) range += 1;
  return range;
}
function enemyAimOffset() {
  let offset = 0;
  while (offset < 100 && enemyFireRange("player", offset + 1) > 0) offset += 1;
  return offset;
}
function engineFacts() {
  return {
    /** px per ms. A player's speed doesn't depend on its level (stars). */
    playerSpeed: moveSpeed(tank("player", "basic")),
    enemySpeed: byLevel((level) => moveSpeed(tank("bot", level))),
    /** px per ms, by the shooter's level; for players, basic = 0 stars, fast = 1 star, ... */
    enemyBulletSpeed: byLevel((level) => bulletSpeed(tank("bot", level))),
    playerBulletSpeed: byLevel((level) => bulletSpeed(tank("player", level))),
    playerBulletLimit: byLevel((level) => bulletLimit(tank("player", level))),
    /** ms between shots */
    playerReloadMs: byLevel((level) => bulletInterval(tank("player", level))),
    enemyPoints: { ...TANK_KILL_SCORE_MAP },
    /** px, top-left corner */
    playerSpawns: [PLAYER_SPAWN_POS.player1, PLAYER_SPAWN_POS.player2],
    enemySpawnX: [...BOT_SPAWN_X],
    maxEnemiesOnField: { ...MAX_BOT_ON_FIELD },
    /** 0-based: the 4th, 11th and 18th enemy carry a power-up */
    powerUpCarriers: [...POWER_UP_BOT_INDICES],
    enemyFireRange: { eagle: enemyFireRange("eagle"), player: enemyFireRange("player") },
    /** px: a bullet's path is this wide and starts this far in from the shooter's side (ai/lane.ts) */
    bulletLane: { offset: BULLET_OFFSET, width: BULLET_WIDTH },
    enemyAimOffset: enemyAimOffset(),
    /** ms the shovel keeps the eagle's wall steel before it is rebuilt as brick */
    shovelSteelMs: SHOVEL_STEEL_DURATION
  };
}

// src/perception.ts
var CLOSE_GAP = 16;
var DIRECTIONS5 = ["up", "down", "left", "right"];
var EPS4 = 0.01;
var FRIENDLY_MARGIN2 = 2;
function turnedPosition(tank2, direction) {
  return isPerpendicular(direction, tank2.direction) ? { x: tank2.rx, y: tank2.ry } : { x: tank2.x, y: tank2.y };
}
function laneTarget(tanks, self, from, direction, kind) {
  if (kind !== "bot" && kind !== "player") return null;
  const { axis, delta } = getDirectionInfo(direction);
  const cross = axis === "x" ? "y" : "x";
  const margin = kind === "player" ? FRIENDLY_MARGIN2 : 0;
  const lo = from[cross] + BULLET_OFFSET - margin;
  const hi = lo + BULLET_WIDTH + 2 * margin;
  let best = null;
  for (const tank2 of tanks) {
    if (tank2 === self || !tank2.alive || tank2.side !== kind) continue;
    if (tank2[cross] + TANK_SIZE <= lo || tank2[cross] >= hi) continue;
    const ahead = delta > 0 ? tank2[axis] - (from[axis] + TANK_SIZE) : from[axis] - (tank2[axis] + TANK_SIZE);
    if (ahead <= -TANK_SIZE) continue;
    if (best == null || ahead < best.distance) best = { id: tank2.tankId, distance: ahead };
  }
  return best?.id ?? null;
}
function laneStrip(from, direction, start, end) {
  const length = end - start;
  switch (direction) {
    case "up":
      return { x: from.x + BULLET_OFFSET, y: from.y - end, width: BULLET_WIDTH, height: length };
    case "down":
      return { x: from.x + BULLET_OFFSET, y: from.y + TANK_SIZE + start, width: BULLET_WIDTH, height: length };
    case "left":
      return { x: from.x - end, y: from.y + BULLET_OFFSET, width: length, height: BULLET_WIDTH };
    case "right":
      return { x: from.x + TANK_SIZE + start, y: from.y + BULLET_OFFSET, width: length, height: BULLET_WIDTH };
  }
}
function exactTerrainDistance(map, from, direction, approx) {
  const strip = laneStrip(from, direction, approx, approx + 4 + EPS4);
  const rects = [
    ...map.brickIndicesIn(strip).map((t) => map.brickRectAt(t)),
    ...map.steelIndicesIn(strip).map((t) => map.steelRectAt(t))
  ];
  if (rects.length === 0) return approx;
  const near = (r) => {
    switch (direction) {
      case "up":
        return from.y - (r.y + r.height);
      case "down":
        return r.y - (from.y + TANK_SIZE);
      case "left":
        return from.x - (r.x + r.width);
      case "right":
        return r.x - (from.x + TANK_SIZE);
    }
  };
  return Math.min(approx + 4, Math.max(approx, Math.min(...rects.map(near))));
}
function view(map, blockers, tank2, from, direction) {
  const { hit, bricks } = scanLane(map, blockers, tank2, from, direction);
  let distance = hit.distance;
  if (hit.kind === "steel" || hit.kind === "eagle") distance = exactTerrainDistance(map, from, direction, distance);
  let brickDistance = null;
  if (bricks > 0) {
    const open = openLane(map, from, direction, FIELD_SIZE);
    const length = open == null ? 0 : getDirectionInfo(direction).axis === "x" ? open.width : open.height;
    brickDistance = Math.round(exactTerrainDistance(map, from, direction, length) * 100) / 100;
  }
  return {
    kind: hit.kind,
    distance: Math.round(distance * 1e3) / 1e3,
    bricks,
    brickDistance,
    tankId: laneTarget(blockers, tank2, from, direction, hit.kind)
  };
}
function playerSight(map, tanks, tank2) {
  const sight = {};
  for (const direction of DIRECTIONS5) {
    sight[direction] = view(map, tanks, tank2, turnedPosition(tank2, direction), direction);
  }
  return sight;
}
var FIRE_RANGE = engineFacts().enemyFireRange.player;
function closeLanes(map, tanks, range = FIRE_RANGE) {
  const lanes = [];
  for (const bot of tanks) {
    if (bot.side !== "bot" || !bot.alive || bot.frozenTimeout > 0) continue;
    const lane = openLane(map, bot, bot.direction, range);
    if (lane == null) continue;
    if (map.eagle != null && testCollide(lane, { ...map.eagle, width: BLOCK_SIZE, height: BLOCK_SIZE }, -EPS4)) {
      const { axis, delta } = getDirectionInfo(bot.direction);
      const size = axis === "x" ? "width" : "height";
      const end = delta > 0 ? map.eagle[axis] : map.eagle[axis] + BLOCK_SIZE;
      if (delta > 0) lane[size] = end - lane[axis];
      else {
        lane[size] = lane[axis] + lane[size] - end;
        lane[axis] = end;
      }
      if (lane[size] <= 0) continue;
    }
    lanes.push({ tankId: bot.tankId, lane });
  }
  return lanes;
}
function enterLane(from, direction, lane, limit) {
  const { axis, delta } = getDirectionInfo(direction);
  const cross = axis === "x" ? "y" : "x";
  const size = (a) => a === "x" ? lane.width : lane.height;
  if (from[cross] >= lane[cross] + size(cross) - EPS4 || from[cross] + TANK_SIZE <= lane[cross] + EPS4) return null;
  const [enter, leave] = delta > 0 ? [lane[axis] - from[axis] - TANK_SIZE, lane[axis] + size(axis) - from[axis]] : [from[axis] - lane[axis] - size(axis), from[axis] + TANK_SIZE - lane[axis]];
  if (leave <= EPS4 || enter > limit - EPS4) return null;
  return Math.max(0, Math.round(enter * 100) / 100);
}
function freeDistance(map, tank2, from, direction) {
  const { axis, delta } = getDirectionInfo(direction);
  const front = delta > 0 ? from[axis] + TANK_SIZE : from[axis];
  let edge = delta > 0 ? Math.ceil(front / 4 + EPS4) * 4 : Math.floor(front / 4 - EPS4) * 4;
  let free = 0;
  for (; ; ) {
    const amount = Math.abs(edge - front);
    if (!canSlide(map, [], tank2, from, axis, delta * amount)) return free;
    free = amount;
    edge += delta * 4;
  }
}
function driveViews(map, tanks, tank2, range = FIRE_RANGE) {
  const lanes = closeLanes(map, tanks, range);
  const views = {};
  for (const direction of DIRECTIONS5) {
    const from = turnedPosition(tank2, direction);
    const free = freeDistance(map, tank2, from, direction);
    const lines = [];
    for (const { tankId, lane } of lanes) {
      const enter = enterLane(from, direction, lane, free + EPS4);
      if (enter != null) lines.push({ tankId, enter });
    }
    const near = [];
    for (const bot of tanks) {
      if (bot.side !== "bot" || !bot.alive) continue;
      const enter = enterNear(from, direction, bot, free + EPS4);
      if (enter != null) near.push({ tankId: bot.tankId, enter });
    }
    views[direction] = {
      free: Math.round(free * 100) / 100,
      lines: lines.sort((a, b) => a.enter - b.enter),
      ice: map.isSnowAt(from.x + TANK_SIZE / 2, from.y + TANK_SIZE / 2),
      near: near.sort((a, b) => a.enter - b.enter)
    };
  }
  return views;
}
function enterNear(from, direction, bot, limit) {
  const { axis, delta } = getDirectionInfo(direction);
  const cross = axis === "x" ? "y" : "x";
  const across = Math.max(0, Math.abs(bot[cross] - from[cross]) - TANK_SIZE);
  if (across > CLOSE_GAP) return null;
  const ahead = delta * (bot[axis] - from[axis]);
  const along = Math.max(0, Math.abs(ahead) - TANK_SIZE);
  if (along <= CLOSE_GAP) return 0;
  if (ahead < 0) return null;
  const enter = along - CLOSE_GAP;
  return enter <= limit ? Math.round(enter * 100) / 100 : null;
}
function inLineOf(map, tanks, box3) {
  return tanks.filter((bot) => {
    if (bot.side !== "bot" || !bot.alive || bot.frozenTimeout > 0) return false;
    const lane = openLane(map, bot, bot.direction, FIELD_SIZE);
    return lane != null && testCollide(lane, box3, -EPS4);
  }).map((bot) => bot.tankId);
}
function shotSpots(map, tanks, tank2, stepMs, range = FIRE_RANGE) {
  const best = /* @__PURE__ */ new Map();
  const lanes = closeLanes(map, tanks, range);
  const risky = (spot) => spot.crosses.some((id) => id !== spot.tankId);
  const perTick = moveSpeed(tank2) * stepMs;
  for (const drive of DIRECTIONS5) {
    const { axis, delta } = getDirectionInfo(drive);
    const from = turnedPosition(tank2, drive);
    const turn = tank2.direction === drive ? 0 : 1;
    for (let step2 = 1; ; step2 += 1) {
      const target = round8(from[axis]) + delta * 8 * step2;
      const amount = target - from[axis];
      if (!canSlide(map, tanks, tank2, from, axis, amount)) break;
      const at = { ...from, [axis]: target };
      for (const face of DIRECTIONS5) {
        if (!isPerpendicular(face, drive)) continue;
        const lane = view(map, tanks, tank2, at, face);
        if (lane.kind !== "bot" || lane.bricks > 0 || lane.tankId == null) continue;
        const ticks = turn + Math.ceil(Math.abs(amount) / perTick - EPS4) + 1;
        const spot = {
          tankId: lane.tankId,
          drive,
          distance: Math.round(Math.abs(amount) * 100) / 100,
          ticks,
          face,
          x: at.x,
          y: at.y,
          shot: lane.distance,
          intoLineOf: inLineOf(map, tanks, { x: at.x, y: at.y, width: TANK_SIZE, height: TANK_SIZE }),
          crosses: lanes.filter((l) => enterLane(from, drive, l.lane, Math.abs(amount)) != null).map((l) => l.tankId)
        };
        const known = best.get(lane.tankId);
        if (known != null && (risky(known) === risky(spot) ? known.ticks <= ticks : !risky(known))) continue;
        best.set(lane.tankId, spot);
      }
    }
  }
  return [...best.values()].sort((a, b) => a.ticks - b.ticks);
}
function driveToTouch(from, direction, rect) {
  const { axis, delta } = getDirectionInfo(direction);
  const cross = axis === "x" ? "y" : "x";
  const size = (a) => a === "x" ? rect.width : rect.height;
  if (from[cross] < rect[cross] - TANK_SIZE || from[cross] > rect[cross] + size(cross)) return null;
  const lo = rect[axis] - TANK_SIZE;
  const hi = rect[axis] + size(axis);
  const distance = delta > 0 ? lo - from[axis] : from[axis] - hi;
  return distance > 0 ? distance : null;
}
var LEG_COST = 16;
var NEXT_SPOT = { up, down, left, right };
function pickupRoutes(map, tank2, powerUps, stepMs, dig = false) {
  const live = powerUps.filter((p2) => !p2.dead);
  if (live.length === 0) return [];
  const search = routeSearch(map, tank2, stepMs, dig);
  const routes = [];
  for (const powerUp of live) {
    const target = powerUp.rect();
    let goal = -1;
    let goalCost = Infinity;
    let shortBy = 0;
    const span = (lo, hi) => [Math.max(0, Math.ceil((lo + 8) / 8)), Math.min(N - 1, Math.floor((hi + 8) / 8))];
    const [col0, col1] = span(target.x - TANK_SIZE, target.x + target.width);
    const [row0, row1] = span(target.y - TANK_SIZE, target.y + target.height);
    for (let row = row0; row <= row1; row += 1) for (let col = col0; col <= col1; col += 1) for (let h = 0; h < 4; h += 1) {
      const state = (row * N + col) * 4 + h;
      if (search.cost[state] === Infinity) continue;
      const end = search.at(Math.floor(state / 4));
      if (end.x > target.x + target.width || end.x + TANK_SIZE < target.x) continue;
      if (end.y > target.y + target.height || end.y + TANK_SIZE < target.y) continue;
      const direction = DIRECTIONS5[state % 4];
      const from = search.legStart(state);
      const touch = driveToTouch(from, direction, target);
      if (touch == null) continue;
      const { axis } = getDirectionInfo(direction);
      const overshoot = Math.abs(end[axis] - from[axis]) - touch;
      const c = search.cost[state] - overshoot;
      if (c < goalCost - EPS4 || Math.abs(c - goalCost) <= EPS4 && search.legs[state] < search.legs[goal]) {
        goal = state;
        goalCost = c;
        shortBy = overshoot;
      }
    }
    if (goal === -1) continue;
    const route = search.route(goal, shortBy);
    routes.push({ x: powerUp.x, y: powerUp.y, legs: route, ticks: search.ticks(route) });
  }
  return routes;
}
function guardPosts(map, tank2, stepMs) {
  if (map.eagle == null) return [];
  const e2 = map.eagle;
  const sides = [
    { side: "top", face: "up", posts: [{ x: e2.x, y: e2.y - TANK_SIZE }, { x: e2.x, y: e2.y - TANK_SIZE - 8 }] },
    { side: "bottom", face: "down", posts: [{ x: e2.x, y: e2.y + TANK_SIZE }, { x: e2.x, y: e2.y + TANK_SIZE + 8 }] },
    { side: "left", face: "left", posts: [{ x: e2.x - TANK_SIZE, y: e2.y }, { x: e2.x - TANK_SIZE - 8, y: e2.y }] },
    { side: "right", face: "right", posts: [{ x: e2.x + TANK_SIZE, y: e2.y }, { x: e2.x + TANK_SIZE + 8, y: e2.y }] }
  ];
  const search = routeSearch(map, tank2, stepMs);
  const out2 = [];
  for (const { side, face, posts } of sides) {
    const post = posts.find((p2) => isInField({ ...p2, width: TANK_SIZE, height: TANK_SIZE }) && search.isOpen(p2));
    if (post == null) continue;
    if (Math.abs(tank2.x - post.x) < 0.5 && Math.abs(tank2.y - post.y) < 0.5) {
      out2.push({ side, x: post.x, y: post.y, face, legs: [], ticks: 0 });
      continue;
    }
    const spot = getTankSpot(post);
    let goal = -1;
    for (let h = 0; h < DIRECTIONS5.length; h += 1) {
      const state = spot * 4 + h;
      if (search.cost[state] < (goal === -1 ? Infinity : search.cost[goal]) - EPS4) goal = state;
    }
    if (goal === -1) {
      out2.push({ side, x: post.x, y: post.y, face, legs: null, ticks: null });
      continue;
    }
    const route = search.route(goal, 0);
    out2.push({ side, x: post.x, y: post.y, face, legs: route, ticks: search.ticks(route) + (DIRECTIONS5[goal % 4] === face ? 0 : 1) });
  }
  return out2;
}
function eagleWallDamaged(map) {
  if (map.eagle == null) return false;
  const e2 = map.eagle;
  for (let x = e2.x - 8; x < e2.x + BLOCK_SIZE + 8; x += 4) {
    for (let y = e2.y - 8; y < e2.y + BLOCK_SIZE + 8; y += 4) {
      if (x >= e2.x && x < e2.x + BLOCK_SIZE && y >= e2.y && y < e2.y + BLOCK_SIZE) continue;
      const piece = { x, y, width: 4, height: 4 };
      if (!isInField(piece)) continue;
      if (!map.collideBrick(piece, -0.1) && !map.collideSteel(piece, -0.1)) return true;
    }
  }
  return false;
}
var routeGrids = /* @__PURE__ */ new WeakMap();
function routeSearch(map, tank2, stepMs, dig = false, holdFireAt = null) {
  const eagle = map.eagle == null ? null : { x: map.eagle.x, y: map.eagle.y, width: BLOCK_SIZE, height: BLOCK_SIZE };
  const at = (t) => spotToTankPos(t);
  const box3 = (p2) => ({ ...p2, width: TANK_SIZE, height: TANK_SIZE });
  let grids = routeGrids.get(map);
  if (grids == null) routeGrids.set(map, grids = /* @__PURE__ */ new Map());
  let grid = grids.get(dig);
  if (grid == null || grid.version !== map.version) {
    const fits2 = buildSpots(map).map((s) => {
      const rect = box3(at(s.t));
      if (eagle != null && testCollide(eagle, rect, -EPS4)) return false;
      if (!dig || s.canPass) return s.canPass;
      return isInField(rect) && !map.collideSteel(rect, -0.01) && !map.collideRiver(rect, -0.01);
    });
    grid = { version: map.version, open: fits2, layers: new Int8Array(N * N * DIRECTIONS5.length).fill(-1) };
    grids.set(dig, grid);
  }
  const open = grid.open;
  const stepLayers = grid.layers;
  const perTick = moveSpeed(tank2) * stepMs;
  const layerTicks = Math.ceil(bulletInterval(tank2) / stepMs - EPS4);
  const layersAhead = (from, axis, amount) => {
    if (!dig) return 0;
    let n = 0;
    const sign = Math.sign(amount);
    const front = sign > 0 ? from[axis] + TANK_SIZE : from[axis];
    for (let d = 0; d < Math.abs(amount) - EPS4; d += 4) {
      const strip = { ...from, width: TANK_SIZE, height: TANK_SIZE };
      strip[axis] = sign > 0 ? front + d : front - d - Math.min(4, Math.abs(amount) - d);
      strip[axis === "x" ? "width" : "height"] = Math.min(4, Math.abs(amount) - d);
      if (map.collideBrick(strip, -EPS4)) n += 1;
    }
    return n;
  };
  const states = N * N * DIRECTIONS5.length;
  const cost = new Array(states).fill(Infinity);
  const px = new Array(states).fill(0);
  const legs = new Array(states).fill(0);
  const dug = new Array(states).fill(0);
  const corner = new Array(states).fill(-1);
  const firstFrom = /* @__PURE__ */ new Map();
  const queue = [];
  const offer = (state, c, p2, l, from, layers = 0) => {
    if (c < cost[state] - EPS4 || Math.abs(c - cost[state]) <= EPS4 && l < legs[state]) {
      cost[state] = c;
      px[state] = p2;
      legs[state] = l;
      dug[state] = layers;
      corner[state] = from;
      queue.push(state);
    }
  };
  const layerPx = layerTicks * perTick;
  const aimsAtHeld = (from, direction) => {
    if (holdFireAt == null) return false;
    const r = holdFireAt;
    switch (direction) {
      case "up":
        return Math.abs(from.x - r.x) < TANK_SIZE && r.y < from.y;
      case "down":
        return Math.abs(from.x - r.x) < TANK_SIZE && r.y > from.y;
      case "left":
        return Math.abs(from.y - r.y) < TANK_SIZE && r.x < from.x;
      default:
        return Math.abs(from.y - r.y) < TANK_SIZE && r.x > from.x;
    }
  };
  for (const [h, direction] of DIRECTIONS5.entries()) {
    const { axis, delta } = getDirectionInfo(direction);
    const from = turnedPosition(tank2, direction);
    if (from[axis === "x" ? "y" : "x"] % 8 !== 0) continue;
    firstFrom.set(direction, from);
    let stop = round8(from[axis]);
    if (delta * (stop - from[axis]) <= EPS4) stop += delta * 8;
    const amount = stop - from[axis];
    const end = { ...from, [axis]: stop };
    const spot = getTankSpot(end);
    if (canSlide(map, [], tank2, from, axis, amount)) {
      if (open[spot]) offer(spot * 4 + h, Math.abs(amount), Math.abs(amount), 1, -1);
    } else if (dig && open[spot] && isInField(box3(end)) && !map.collideSteel(box3(end), -0.01) && !map.collideRiver(box3(end), -0.01)) {
      const layers = layersAhead(from, axis, amount);
      if (layers > 0 && !aimsAtHeld(from, direction)) offer(spot * 4 + h, Math.abs(amount) + layers * layerPx, Math.abs(amount), 1, -1, layers);
    }
  }
  const done = new Uint8Array(states);
  while (queue.length > 0) {
    let best = 0;
    for (let i = 1; i < queue.length; i += 1) if (cost[queue[i]] < cost[queue[best]]) best = i;
    const state = queue.splice(best, 1)[0];
    if (done[state]) continue;
    done[state] = 1;
    const spot = Math.floor(state / 4);
    for (const [h, direction] of DIRECTIONS5.entries()) {
      const next = NEXT_SPOT[direction](spot);
      if (next == null || !open[next]) continue;
      const turning = h !== state % 4;
      const { axis, delta } = getDirectionInfo(direction);
      if (stepLayers[spot * 4 + h] === -1) stepLayers[spot * 4 + h] = layersAhead(at(spot), axis, delta * 8);
      const layers = stepLayers[spot * 4 + h];
      if (layers > 0 && aimsAtHeld(at(spot), direction)) continue;
      offer(
        next * 4 + h,
        cost[state] + 8 + (turning ? LEG_COST : 0) + layers * layerPx,
        px[state] + 8,
        legs[state] + (turning ? 1 : 0),
        turning ? state : corner[state],
        dug[state] + layers
      );
    }
  }
  const drive = (distance) => Math.ceil(distance / perTick - EPS4);
  const legStart = (state) => corner[state] === -1 ? firstFrom.get(DIRECTIONS5[state % 4]) : at(Math.floor(corner[state] / 4));
  const route = (goal, cut) => {
    const legsOut = [];
    for (let state = goal, c = cut; state !== -1; state = corner[state], c = 0) {
      const direction = DIRECTIONS5[state % 4];
      const { axis } = getDirectionInfo(direction);
      const distance = Math.abs(at(Math.floor(state / 4))[axis] - legStart(state)[axis]) - c;
      const bricks = dug[state] - (corner[state] === -1 ? 0 : dug[corner[state]]);
      legsOut.unshift({ direction, distance: Math.round(distance * 1e3) / 1e3, ...bricks > 0 ? { bricks } : {} });
    }
    return legsOut;
  };
  const ticks = (r) => r.reduce((sum, leg, i) => sum + (i === 0 && leg.direction === tank2.direction ? 0 : 1) + drive(leg.distance) + (leg.bricks ?? 0) * layerTicks, 0);
  const isOpen = (p2) => p2.x % 8 === 0 && p2.y % 8 === 0 && open[getTankSpot(p2)] === true;
  return { states, cost, legs, at, legStart, route, ticks, isOpen };
}
function enemyAim(map, tanks, bot, stepMs, bullets = []) {
  const players = tanks.filter((t) => t.side === "player");
  const aim = view(map, players, bot, bot, bot.direction);
  if (aim.kind === "player") {
    const target = players.find((t) => t.tankId === aim.tankId);
    const cross = getDirectionInfo(bot.direction).axis === "x" ? "y" : "x";
    if (target != null) {
      const its = bulletSpeed(bot) * stepMs;
      aim.dodges = dodges(map, tanks, target, cross, bot[cross] + BULLET_OFFSET, stepMs);
      for (const d of aim.dodges) d.window = Math.max(0, d.ticks - Math.floor(aim.distance / its + EPS4) - 1);
      const face = OPPOSITE2[bot.direction];
      const from = turnedPosition(target, face);
      aim.replyOffset = Math.abs(from[cross] - bot[cross]);
      const back = view(map, tanks, target, from, face);
      const ready = fireIn(target, bullets, stepMs);
      aim.shootWindow = null;
      if (back.kind === "bot" && back.tankId === bot.tankId && back.bricks === 0) {
        if (ready == null || bot.hp > 1) aim.shootWindow = null;
        else if (aim.replyOffset <= BULLET_SIZE) aim.shootWindow = Math.max(0, ready - Math.floor(aim.distance / its + EPS4));
        else aim.shootWindow = ready + Math.floor(back.distance / (bulletSpeed(target) * stepMs) + EPS4) + 1;
      }
    }
  }
  return aim;
}
function fireIn(tank2, bullets, stepMs) {
  const active = bullets.filter((b) => b.tankId === tank2.tankId && !b.dead).length;
  if (active >= bulletLimit(tank2)) return null;
  return tank2.cooldown <= 0 ? 0 : Math.ceil(tank2.cooldown / stepMs - EPS4);
}
function ghostAt(spawn) {
  return {
    alive: true,
    side: "player",
    tankId: -1,
    direction: "up",
    x: spawn.x,
    y: spawn.y,
    rx: spawn.x,
    ry: spawn.y,
    rect: () => ({ x: spawn.x, y: spawn.y, width: TANK_SIZE, height: TANK_SIZE })
  };
}
function spawnSight(map, tanks, spawn) {
  const ghost2 = ghostAt(spawn);
  const sight = {};
  for (const direction of DIRECTIONS5) sight[direction] = view(map, tanks, ghost2, spawn, direction);
  return sight;
}
function aimsAtSpawn(map, tanks, spawn) {
  const ghost2 = ghostAt(spawn);
  const players = [...tanks.filter((t) => t.side === "player"), ghost2];
  const aims = [];
  for (const bot of tanks) {
    if (bot.side !== "bot" || !bot.alive) continue;
    const lane = view(map, players, bot, bot, bot.direction);
    if (lane.kind === "player" && lane.tankId === -1) {
      aims.push({ tankId: bot.tankId, distance: lane.distance, bricks: lane.bricks });
    }
  }
  return aims;
}
function canSlide(map, tanks, tank2, from, axis, amount) {
  const swept = { x: from.x, y: from.y, width: TANK_SIZE, height: TANK_SIZE };
  swept[axis === "x" ? "width" : "height"] += Math.abs(amount);
  if (amount < 0) swept[axis] += amount;
  if (swept.x < 0 || swept.y < 0 || swept.x + swept.width > FIELD_SIZE || swept.y + swept.height > FIELD_SIZE) {
    return false;
  }
  const eagle = map.eagle == null ? null : { x: map.eagle.x, y: map.eagle.y, width: BLOCK_SIZE, height: BLOCK_SIZE };
  if (map.collideBrick(swept, -EPS4) || map.collideSteel(swept, -EPS4) || map.collideRiver(swept, -EPS4) || eagle != null && testCollide(eagle, swept, -EPS4)) {
    return false;
  }
  return !tanks.some((t) => t !== tank2 && t.alive && testCollide(t.rect(), swept, -EPS4));
}
function dodges(map, tanks, tank2, cross, laneLo, stepMs) {
  const options = [];
  const perTick = moveSpeed(tank2) * stepMs;
  for (const direction of DIRECTIONS5) {
    const { axis, delta } = getDirectionInfo(direction);
    if (axis !== cross) continue;
    const from = turnedPosition(tank2, direction);
    const distance = delta > 0 ? laneLo + BULLET_SIZE - from[cross] : from[cross] + TANK_SIZE - laneLo;
    const needed = Math.max(0, distance);
    const end = { x: from.x, y: from.y, width: TANK_SIZE, height: TANK_SIZE };
    end[cross] += delta * needed;
    options.push({
      direction,
      distance: Math.round(needed * 100) / 100,
      ticks: (tank2.direction === direction ? 0 : 1) + Math.ceil(needed / perTick - EPS4),
      clear: canSlide(map, tanks, tank2, from, cross, delta * needed),
      intoLineOf: inLineOf(map, tanks, end)
    });
  }
  return options;
}
var OPPOSITE2 = { up: "down", down: "up", left: "right", right: "left" };
function cancellingBullet(map, bullets, bullet) {
  const { axis, delta } = getDirectionInfo(bullet.direction);
  const cross = axis === "x" ? "y" : "x";
  for (const other of bullets) {
    if (other.dead || other.side !== "player" || other.direction !== OPPOSITE2[bullet.direction]) continue;
    if (Math.abs(other[cross] - bullet[cross]) >= BULLET_SIZE) continue;
    const [lo, hi] = delta > 0 ? [bullet[axis] + BULLET_SIZE, other[axis]] : [other[axis] + BULLET_SIZE, bullet[axis]];
    if (hi < lo - BULLET_SIZE) continue;
    const between2 = axis === "x" ? { x: Math.min(lo, hi), y: bullet.y, width: Math.abs(hi - lo), height: BULLET_SIZE } : { x: bullet.x, y: Math.min(lo, hi), width: BULLET_SIZE, height: Math.abs(hi - lo) };
    if (hi > lo && (map.collideBrick(between2, -EPS4) || map.collideSteel(between2, -EPS4))) continue;
    return other.bulletId;
  }
  return null;
}
function threatsTo(map, tanks, bullets, tank2, stepMs) {
  const threats = [];
  const ctx = { bullets };
  for (const bullet of bullets) {
    if (bullet.dead || bullet.side !== "bot") continue;
    const { axis, delta } = getDirectionInfo(bullet.direction);
    const cross = axis === "x" ? "y" : "x";
    if (bullet[cross] + BULLET_SIZE <= tank2[cross] || bullet[cross] >= tank2[cross] + TANK_SIZE) continue;
    const [lo, hi] = delta > 0 ? [bullet[axis] + BULLET_SIZE, tank2[axis]] : [tank2[axis] + TANK_SIZE, bullet[axis]];
    if (hi < lo) continue;
    const between2 = axis === "x" ? { x: lo, y: bullet.y, width: hi - lo, height: BULLET_SIZE } : { x: bullet.x, y: lo, width: BULLET_SIZE, height: hi - lo };
    if (hi > lo && (map.collideBrick(between2, -EPS4) || map.collideSteel(between2, -EPS4))) continue;
    const gun = turnedPosition(tank2, OPPOSITE2[bullet.direction])[cross] + BULLET_OFFSET;
    threats.push({
      bulletId: bullet.bulletId,
      ticks: Math.ceil((hi - lo) / (bullet.speed * stepMs)),
      canShootDown: counterFire(tank2, ctx, bullet) != null,
      lineUp: Math.abs(bullet[cross] - gun) < BULLET_SIZE,
      cancelledBy: cancellingBullet(map, bullets, bullet),
      dodges: dodges(map, tanks, tank2, cross, bullet[cross], stepMs)
    });
  }
  return threats.sort((a, b) => a.ticks - b.ticks);
}

// import("../../battle-city/src/stages/stage-*.json") in src/stages.ts
var globImport_battle_city_src_stages_stage_json = __glob({
  "../../battle-city/src/stages/stage-1.json": () => Promise.resolve().then(() => __toESM(require_stage_1())),
  "../../battle-city/src/stages/stage-10.json": () => Promise.resolve().then(() => __toESM(require_stage_10())),
  "../../battle-city/src/stages/stage-11.json": () => Promise.resolve().then(() => __toESM(require_stage_11())),
  "../../battle-city/src/stages/stage-12.json": () => Promise.resolve().then(() => __toESM(require_stage_12())),
  "../../battle-city/src/stages/stage-13.json": () => Promise.resolve().then(() => __toESM(require_stage_13())),
  "../../battle-city/src/stages/stage-14.json": () => Promise.resolve().then(() => __toESM(require_stage_14())),
  "../../battle-city/src/stages/stage-15.json": () => Promise.resolve().then(() => __toESM(require_stage_15())),
  "../../battle-city/src/stages/stage-16.json": () => Promise.resolve().then(() => __toESM(require_stage_16())),
  "../../battle-city/src/stages/stage-17.json": () => Promise.resolve().then(() => __toESM(require_stage_17())),
  "../../battle-city/src/stages/stage-18.json": () => Promise.resolve().then(() => __toESM(require_stage_18())),
  "../../battle-city/src/stages/stage-19.json": () => Promise.resolve().then(() => __toESM(require_stage_19())),
  "../../battle-city/src/stages/stage-2.json": () => Promise.resolve().then(() => __toESM(require_stage_2())),
  "../../battle-city/src/stages/stage-20.json": () => Promise.resolve().then(() => __toESM(require_stage_20())),
  "../../battle-city/src/stages/stage-21.json": () => Promise.resolve().then(() => __toESM(require_stage_21())),
  "../../battle-city/src/stages/stage-22.json": () => Promise.resolve().then(() => __toESM(require_stage_22())),
  "../../battle-city/src/stages/stage-23.json": () => Promise.resolve().then(() => __toESM(require_stage_23())),
  "../../battle-city/src/stages/stage-24.json": () => Promise.resolve().then(() => __toESM(require_stage_24())),
  "../../battle-city/src/stages/stage-25.json": () => Promise.resolve().then(() => __toESM(require_stage_25())),
  "../../battle-city/src/stages/stage-26.json": () => Promise.resolve().then(() => __toESM(require_stage_26())),
  "../../battle-city/src/stages/stage-27.json": () => Promise.resolve().then(() => __toESM(require_stage_27())),
  "../../battle-city/src/stages/stage-28.json": () => Promise.resolve().then(() => __toESM(require_stage_28())),
  "../../battle-city/src/stages/stage-29.json": () => Promise.resolve().then(() => __toESM(require_stage_29())),
  "../../battle-city/src/stages/stage-3.json": () => Promise.resolve().then(() => __toESM(require_stage_3())),
  "../../battle-city/src/stages/stage-30.json": () => Promise.resolve().then(() => __toESM(require_stage_30())),
  "../../battle-city/src/stages/stage-31.json": () => Promise.resolve().then(() => __toESM(require_stage_31())),
  "../../battle-city/src/stages/stage-32.json": () => Promise.resolve().then(() => __toESM(require_stage_32())),
  "../../battle-city/src/stages/stage-33.json": () => Promise.resolve().then(() => __toESM(require_stage_33())),
  "../../battle-city/src/stages/stage-34.json": () => Promise.resolve().then(() => __toESM(require_stage_34())),
  "../../battle-city/src/stages/stage-35.json": () => Promise.resolve().then(() => __toESM(require_stage_35())),
  "../../battle-city/src/stages/stage-4.json": () => Promise.resolve().then(() => __toESM(require_stage_4())),
  "../../battle-city/src/stages/stage-5.json": () => Promise.resolve().then(() => __toESM(require_stage_5())),
  "../../battle-city/src/stages/stage-6.json": () => Promise.resolve().then(() => __toESM(require_stage_6())),
  "../../battle-city/src/stages/stage-7.json": () => Promise.resolve().then(() => __toESM(require_stage_7())),
  "../../battle-city/src/stages/stage-8.json": () => Promise.resolve().then(() => __toESM(require_stage_8())),
  "../../battle-city/src/stages/stage-9.json": () => Promise.resolve().then(() => __toESM(require_stage_9()))
});

// src/stages.ts
var STAGE_COUNT = 35;
var STAGES = await Promise.all(
  Array.from({ length: STAGE_COUNT }, async (_, i) => {
    const n = i + 1;
    const json = await globImport_battle_city_src_stages_stage_json(`../../battle-city/src/stages/stage-${n}.json`);
    return json.default;
  })
);
function findStage(name) {
  return STAGES.find((stage2) => String(stage2.name) === name);
}

// src/versus.ts
var turned = (p2, size = BLOCK_SIZE) => ({
  x: FIELD_SIZE - size - p2.x,
  y: FIELD_SIZE - size - p2.y
});
var BOTTOM_EAGLE = { x: 6 * BLOCK_SIZE, y: 12 * BLOCK_SIZE, width: BLOCK_SIZE, height: BLOCK_SIZE };
var TOP_EAGLE = { ...turned(BOTTOM_EAGLE), width: BLOCK_SIZE, height: BLOCK_SIZE };
var MIRROR_SHIFT_PX = 1;
var MIRROR_EDGE_PX = 0.01;
var VERSUS_SPAWNS = [PLAYER_SPAWN_POS.player1, turned(PLAYER_SPAWN_POS.player1)];
var POWER_UP_PAIR_MS = 2e4;
var VERSUS_POWER_UPS = ["tank", "star", "helmet"];
var COLLECT_PAIR_MS = 5e3;
var COLLECT_PICTURES = ["tank", "star", "grenade", "timer", "helmet", "shovel"];
var collected = /* @__PURE__ */ new WeakMap();
var TOP_EAGLE_CELLS = /* @__PURE__ */ new Set();
for (let row = TOP_EAGLE.y / ITEM_SIZE_MAP.STEEL; row < (TOP_EAGLE.y + TOP_EAGLE.height) / ITEM_SIZE_MAP.STEEL; row += 1) {
  for (let col = TOP_EAGLE.x / ITEM_SIZE_MAP.STEEL; col < (TOP_EAGLE.x + TOP_EAGLE.width) / ITEM_SIZE_MAP.STEEL; col += 1) {
    TOP_EAGLE_CELLS.add(row * N_MAP.STEEL + col);
  }
}
var topEagleHits = /* @__PURE__ */ new WeakSet();
function turnGrid(cells, n) {
  const at = (row, col) => cells[(n - 1 - row) * n + (n - 1 - col)];
  for (let row = 0; row < Math.floor(n / 2); row += 1) {
    for (let col = 0; col < n; col += 1) cells[row * n + col] = at(row, col);
  }
  if (n % 2 === 1) {
    const mid = (n - 1) / 2;
    for (let col = 0; col < mid; col += 1) cells[mid * n + col] = at(mid, col);
  }
}
function turnTerrain(map, game = "duel") {
  turnGrid(map.bricks, N_MAP.BRICK);
  turnGrid(map.steels, N_MAP.STEEL);
  turnGrid(map.rivers, N_MAP.RIVER);
  turnGrid(map.snows, N_MAP.SNOW);
  turnGrid(map.forests, N_MAP.FOREST);
  if (game === "duel") setSteel(map, TOP_EAGLE, true);
  else {
    map.eagle = null;
    map.version += 1;
  }
}
function setSteel(map, rect, on) {
  const size = ITEM_SIZE_MAP.STEEL;
  for (let row = rect.y / size; row < (rect.y + rect.height) / size; row += 1) {
    for (let col = rect.x / size; col < (rect.x + rect.width) / size; col += 1) {
      map.steels[row * N_MAP.STEEL + col] = on;
    }
  }
  map.version += 1;
}
function applyVersusRules(scene, game = "duel", hit = "respawn", mirrored = false, fairPickups = false) {
  const s = scene;
  s.borrowLives = () => {
  };
  s.judge = () => {
  };
  const spawnPlayer = s.spawnPlayer.bind(s);
  const owner = /* @__PURE__ */ new Map();
  const own = (slot) => {
    const p2 = slot;
    if (p2.flicker != null) owner.set(p2.flicker.tank.tankId, s.players.indexOf(p2));
  };
  if (mirrored) {
    let driving;
    const drive = s.drive.bind(s);
    s.drive = (tank2, controller, ctx, delta) => {
      const before = s.bullets.length;
      driving = owner.get(tank2.tankId);
      drive(tank2, controller, ctx, delta);
      driving = void 0;
      if (owner.get(tank2.tankId) === 1) mirrorReserved(tank2, ctx.world);
      for (const b of s.bullets.slice(before)) {
        if (owner.get(b.tankId) !== 1) continue;
        if (b.direction === "up" || b.direction === "down") b.x = b.lastX = b.x + MIRROR_SHIFT_PX;
        else b.y = b.lastY = b.y + MIRROR_SHIFT_PX;
      }
    };
    const mirroredLookup = (lookup) => (rect) => s.bullets.some((b) => owner.get(b.tankId) === 1 && sameRect(bulletMBR(b), rect)) ? lookup({ ...rect, x: rect.x - MIRROR_EDGE_PX, y: rect.y - MIRROR_EDGE_PX }) : lookup(rect);
    scene.map.brickIndicesIn = mirroredLookup(scene.map.brickIndicesIn.bind(scene.map));
    scene.map.steelIndicesIn = mirroredLookup(scene.map.steelIndicesIn.bind(scene.map));
    const isSnowAt = scene.map.isSnowAt.bind(scene.map);
    scene.map.isSnowAt = (px, py) => driving === 1 ? isSnowAt(px - MIRROR_EDGE_PX, py - MIRROR_EDGE_PX) : isSnowAt(px, py);
  }
  if (mirrored && fairPickups) {
    const t = scene;
    t.handlePickup = () => {
      const takes = [];
      for (const u of t.powerUps) {
        if (u.dead) continue;
        const touching = t.players.filter((slot) => slot.tank != null && slot.tank.alive && testCollide(u.rect(), slot.tank.rect()));
        if (touching.length === 0) continue;
        const q = turned(u);
        const p1Side = u.y > q.y || u.y === q.y && u.x < q.x;
        takes.push([u, touching.length === 1 ? touching[0] : t.players[p1Side ? 0 : 1]]);
      }
      for (const [u, slot] of takes) {
        u.dead = true;
        t.audio.play("powerup_pick");
        t.addScore(slot, POWER_UP_SCORE);
        t.scorePopups.push(new ScorePopup(POWER_UP_SCORE, u.x, u.y));
        t.applyPowerUp(u.name, slot, slot.tank);
      }
    };
  }
  if (game === "collect") {
    const counts = [0, 0];
    collected.set(scene, counts);
    s.applyPowerUp = (_name, slot) => {
      counts[s.players.indexOf(slot)] += 1;
    };
    s.spawnPlayer = (slot) => {
      const p2 = slot;
      const lives = p2.state.lives;
      spawnPlayer(slot);
      p2.state.lives = lives;
      own(slot);
      if (p2 === s.players[1] && p2.flicker != null) p2.flicker.tank.direction = "down";
    };
    if (hit === "freeze") return;
    const applyHit2 = s.applyHit.bind(s);
    s.applyHit = (h) => {
      if (h.bullet.side === "player" && h.target.side === "player") {
        if (!h.target.alive || owner.get(h.bullet.tankId) === owner.get(h.target.tankId)) return;
        const slot = s.players.find((p2) => p2.tank === h.target);
        if (slot != null) s.killPlayer(slot);
        return;
      }
      applyHit2(h);
    };
    return;
  }
  const map = scene.map;
  if (mirrored) {
    const steelIndicesIn = map.steelIndicesIn;
    map.steelIndicesIn = (rect) => {
      const cells = steelIndicesIn(rect);
      if (!testCollide(TOP_EAGLE, rect) || !s.bullets.some((b) => !b.dead && sameRect(bulletMBR(b), rect))) return cells;
      return [.../* @__PURE__ */ new Set([...cells, ...[...TOP_EAGLE_CELLS].filter((c) => map.steels[c])])];
    };
    const brickIndicesIn = map.brickIndicesIn;
    map.brickIndicesIn = (rect) => {
      if (testCollide(TOP_EAGLE, rect) && s.bullets.some((b) => b.dead && sameRect(spreadBullet(b), rect))) topEagleHits.add(scene);
      return brickIndicesIn(rect);
    };
  } else {
    const steelIndicesIn = map.steelIndicesIn.bind(map);
    map.steelIndicesIn = (rect) => {
      const cells = steelIndicesIn(rect);
      if (cells.some((c) => TOP_EAGLE_CELLS.has(c)) && s.bullets.some((b) => sameRect(bulletMBR(b), rect))) {
        topEagleHits.add(scene);
      }
      return cells;
    };
  }
  const applyHit = s.applyHit.bind(s);
  s.applyHit = (hit2) => {
    if (hit2.bullet.side === "player" && hit2.target.side === "player") {
      if (!hit2.target.alive || owner.get(hit2.bullet.tankId) === owner.get(hit2.target.tankId)) return;
      const slot = s.players.find((p2) => p2.tank === hit2.target);
      if (slot != null) s.killPlayer(slot);
      return;
    }
    applyHit(hit2);
  };
  s.spawnPlayer = (slot) => {
    spawnPlayer(slot);
    own(slot);
    const p2 = slot;
    if (p2 === s.players[1] && p2.flicker != null) p2.flicker.tank.direction = "down";
  };
}
function updateVersusPowerUps(scene, random, lastPairAt) {
  if (scene.time - lastPairAt < POWER_UP_PAIR_MS) return lastPairAt;
  const valid = validPowerUpPositions(scene.map);
  const key = (p2) => `${p2.x},${p2.y}`;
  const ok = new Set(valid.map(key));
  const spots = valid.filter((p2) => {
    const q = turned(p2);
    return ok.has(key(q)) && (Math.abs(p2.x - q.x) >= BLOCK_SIZE || Math.abs(p2.y - q.y) >= BLOCK_SIZE);
  });
  const name = VERSUS_POWER_UPS[Math.floor(random() * VERSUS_POWER_UPS.length)];
  const spot = spots[Math.floor(random() * spots.length)];
  for (const p2 of scene.powerUps) p2.dead = true;
  scene.powerUps.length = 0;
  if (spot != null) {
    const other = turned(spot);
    scene.powerUps.push(new PowerUp(name, spot.x, spot.y), new PowerUp(name, other.x, other.y));
  }
  return lastPairAt + POWER_UP_PAIR_MS;
}
function pairPlaces(map) {
  const valid = validPowerUpPositions(map);
  const key = (p2) => `${p2.x},${p2.y}`;
  const ok = new Set(valid.map(key));
  return valid.filter((p2) => {
    const q = turned(p2);
    return ok.has(key(q)) && (Math.abs(p2.x - q.x) >= BLOCK_SIZE || Math.abs(p2.y - q.y) >= BLOCK_SIZE) && (p2.y < q.y || p2.y === q.y && p2.x < q.x);
  }).map((p2) => [p2, turned(p2)]);
}
function pairSpots(scene) {
  const valid = validPowerUpPositions(scene.map);
  const key = (p2) => `${p2.x},${p2.y}`;
  const ok = new Set(valid.map(key));
  const apart2 = (p2, q) => Math.abs(p2.x - q.x) >= BLOCK_SIZE || Math.abs(p2.y - q.y) >= BLOCK_SIZE;
  return valid.filter((p2) => {
    const q = turned(p2);
    return ok.has(key(q)) && apart2(p2, q) && scene.powerUps.every((u) => u.dead || apart2(p2, u) && apart2(q, u));
  });
}
function updateCollectPowerUps(scene, random, lastPairAt) {
  if (scene.time - lastPairAt < COLLECT_PAIR_MS - 1e-6) return lastPairAt;
  const spots = pairSpots(scene);
  const name = COLLECT_PICTURES[Math.floor(random() * COLLECT_PICTURES.length)];
  const spot = spots[Math.floor(random() * spots.length)];
  if (spot != null) {
    const other = turned(spot);
    scene.powerUps.push(new PowerUp(name, spot.x, spot.y), new PowerUp(name, other.x, other.y));
  }
  return Math.max(0, lastPairAt + COLLECT_PAIR_MS);
}
function collectedCounts(scene) {
  return [...collected.get(scene) ?? [0, 0]];
}
function collectResult(scene) {
  const [a, b] = collectedCounts(scene);
  return a > b ? "p1" : b > a ? "p2" : "draw";
}
var sameRect = (a, b) => a.x === b.x && a.y === b.y && a.width === b.width && a.height === b.height;
function mirrorReserved(tank2, world) {
  const { axis } = getDirectionInfo(tank2.direction);
  const reserved = axis === "x" ? "rx" : "ry";
  const coord = tank2[axis];
  if (coord % 8 !== 4 || tank2[reserved] !== coord + 4) return;
  tank2[axis] = coord - 4;
  const free = canTankMove(world, tank2);
  tank2[axis] = coord;
  if (free) tank2[reserved] = coord - 4;
}
function hitTopEagle(scene) {
  return topEagleHits.has(scene);
}
function versusResult(scene, topEagleHit) {
  const out2 = (i) => {
    const p2 = scene.players[i];
    return p2.tank == null && p2.flicker == null && p2.state.lives <= 0 && p2.respawnTimer <= 0;
  };
  const p1Lost = scene.map.eagleBroken || out2(0);
  const p2Lost = topEagleHit || out2(1);
  if (p1Lost && p2Lost) return "draw";
  if (p1Lost) return "p2";
  if (p2Lost) return "p1";
  return null;
}

// src/versus-view.ts
var DIRECTIONS6 = ["up", "down", "left", "right"];
var FLIP = { up: "down", down: "up", left: "right", right: "left" };
var EPS5 = 0.01;
var VIEW_SPAWNS = [VERSUS_SPAWNS[0], turned(VERSUS_SPAWNS[0])];
function as(t, side) {
  return Object.assign(Object.create(t), { side });
}
function viewMap(map, turn, game) {
  const cells = (c) => turn ? [...c].reverse() : [...c];
  const view2 = new TerrainMap({
    bricks: cells(map.bricks),
    steels: cells(map.steels),
    rivers: cells(map.rivers),
    snows: cells(map.snows),
    forests: cells(map.forests),
    eagle: null
  });
  if (game === "duel") {
    setSteel(view2, BOTTOM_EAGLE, true);
    setSteel(view2, TOP_EAGLE, true);
  }
  return view2;
}
function turnedTank(t) {
  const copy = Object.assign(Object.create(Object.getPrototypeOf(t)), t);
  const at = turned(t);
  const snapped = turned({ x: t.rx, y: t.ry });
  return Object.assign(copy, { x: at.x, y: at.y, rx: snapped.x, ry: snapped.y, direction: FLIP[t.direction] });
}
function turnedBullet(b) {
  const copy = Object.assign(Object.create(Object.getPrototypeOf(b)), b);
  const at = turned(b, BULLET_SIZE);
  const last = turned({ x: b.lastX, y: b.lastY }, BULLET_SIZE);
  return Object.assign(copy, { x: at.x, y: at.y, lastX: last.x, lastY: last.y, direction: FLIP[b.direction] });
}
function turnedPowerUp(p2) {
  return Object.assign(Object.create(Object.getPrototypeOf(p2)), p2, turned(p2));
}
function atStart(t, at, direction) {
  return Object.assign(Object.create(Object.getPrototypeOf(t)), t, { x: at.x, y: at.y, rx: at.x, ry: at.y, direction });
}
function nearerAverage(map, tank2, ups, stepMs, need) {
  const ticks = new Map(pickupRoutes(map, tank2, ups, stepMs, true).map((r) => [`${r.x},${r.y}`, r.ticks]));
  let sum = 0;
  let n = 0;
  const reached = [];
  for (let i = 0; i < ups.length; i += 2) {
    const t = Math.min(ticks.get(`${ups[i].x},${ups[i].y}`) ?? Infinity, ticks.get(`${ups[i + 1].x},${ups[i + 1].y}`) ?? Infinity);
    reached.push(t < Infinity);
    if (t === Infinity) {
      if (need != null && need[i / 2]) return null;
      continue;
    }
    sum += t;
    n += 1;
  }
  return n === 0 ? null : { average: sum / n, reached };
}
var waitingSpots = /* @__PURE__ */ new WeakMap();
function waitingSpot(scene, viewer, map, tank2, stepMs) {
  const places = pairPlaces(map);
  const ups = places.flatMap(([p2, q]) => [new PowerUp("star", p2.x, p2.y), new PowerUp("star", q.x, q.y)]);
  const here = nearerAverage(map, tank2, ups, stepMs, null);
  if (here == null) return null;
  let byReader = waitingSpots.get(scene);
  if (byReader == null) waitingSpots.set(scene, byReader = /* @__PURE__ */ new Map());
  let best = byReader.get(viewer);
  if (best == null || best.version !== scene.map.version) {
    best = { version: scene.map.version, spot: null, average: Infinity };
    for (const s of buildSpots(map)) {
      const row = getRow(s.t);
      const col = s.t - row * N;
      if (!s.canPass || row % 2 === 0 || col % 2 === 0) continue;
      const at = spotToTankPos(s.t);
      const r = nearerAverage(map, atStart(tank2, at, "up"), ups, stepMs, here.reached);
      if (r != null && r.average < best.average - EPS5) best = { ...best, spot: at, average: r.average };
    }
    byReader.set(viewer, best);
  }
  if (best.spot == null) return null;
  const goal = best.spot;
  const search = routeSearch(map, tank2, stepMs, true);
  let state = -1;
  for (let h = 0; h < 4; h += 1) {
    const st = getTankSpot(goal) * 4 + h;
    if (search.cost[st] < (state === -1 ? Infinity : search.cost[state]) - EPS5) state = st;
  }
  const there = Math.abs(tank2.x - goal.x) < 0.5 && Math.abs(tank2.y - goal.y) < 0.5;
  if (!there && state === -1) return null;
  const legs = there ? [] : search.route(state, 0);
  return { ...goal, average: best.average, here: here.average, places: places.length, legs, ticks: there ? 0 : search.ticks(legs) };
}
function ghost(at) {
  return {
    alive: true,
    side: "bot",
    tankId: -1,
    direction: "up",
    x: at.x,
    y: at.y,
    rx: at.x,
    ry: at.y,
    rect: () => ({ x: at.x, y: at.y, width: TANK_SIZE, height: TANK_SIZE })
  };
}
var box = (at) => ({ x: at.x, y: at.y, width: TANK_SIZE, height: TANK_SIZE });
function withBase(lane, from, direction) {
  if (lane.kind !== "steel") return lane;
  const strip = laneStrip(from, direction, lane.distance, lane.distance + 4);
  if (testCollide(strip, BOTTOM_EAGLE, -EPS5)) return { ...lane, base: "yours" };
  if (testCollide(strip, TOP_EAGLE, -EPS5)) return { ...lane, base: "theirs" };
  return lane;
}
function sightOf(map, tanks, tank2, clock = null, target = "theirs") {
  const sight = playerSight(map, tanks, tank2);
  const out2 = {};
  for (const d of DIRECTIONS6) {
    const from = turnedPosition(tank2, d);
    out2[d] = withBase(sight[d], from, d);
    if (clock != null && out2[d].base === target) out2[d].shootTicks = clock(tank2, from, d, target === "theirs" ? TOP_EAGLE : BOTTOM_EAGLE);
  }
  return out2;
}
function trialBullet(at, direction, speed, power) {
  return {
    direction,
    speed,
    power,
    x: at.x,
    y: at.y,
    lastX: at.x,
    lastY: at.y,
    dead: false,
    rect() {
      return { x: this.x, y: this.y, width: BULLET_SIZE, height: BULLET_SIZE };
    },
    lastRect() {
      return { x: this.lastX, y: this.lastY, width: BULLET_SIZE, height: BULLET_SIZE };
    }
  };
}
function shootTicks(map, tank2, at, face, target, stepMs, mirrored = false, limit = 3600) {
  const copy = new TerrainMap({
    bricks: [...map.bricks],
    steels: [...map.steels],
    rivers: map.rivers,
    snows: map.snows,
    forests: map.forests,
    eagle: null
  });
  const shooter = Object.assign(Object.create(tank2), { x: at.x, y: at.y, direction: face });
  const { axis, delta } = getDirectionInfo(face);
  const muzzle = bulletStartPosition(shooter);
  const p2 = mirrored && target === 0;
  if (p2) muzzle[axis === "x" ? "y" : "x"] += MIRROR_SHIFT_PX;
  const lookup = (rect) => p2 ? { ...rect, x: rect.x - MIRROR_EDGE_PX, y: rect.y - MIRROR_EDGE_PX } : rect;
  const box3 = target === 0 ? BOTTOM_EAGLE : TOP_EAGLE;
  const bySpread = target === 0 || mirrored;
  const border = borderCollisionRect(FIELD_SIZE);
  let bullets = [];
  let cooldown = 0;
  for (let tick = 1; tick <= limit; tick += 1) {
    let next = cooldown <= 0 ? 0 : cooldown - stepMs;
    if (cooldown <= 0 && bullets.length < bulletLimit(shooter)) {
      bullets.push(trialBullet(muzzle, face, bulletSpeed(shooter), bulletPower(shooter)));
      next = bulletInterval(shooter);
    }
    cooldown = next;
    for (const b of bullets) {
      b.lastX = b.x;
      b.lastY = b.y;
      b[axis] += delta * b.speed * stepMs;
    }
    let hit = false;
    const found = bullets.map((b) => {
      const mbr = getMBR(b.lastRect(), b.rect());
      const rects = [];
      if (bySpread && testCollide(box3, mbr)) rects.push(box3);
      for (const t of copy.brickIndicesIn(lookup(mbr))) rects.push(copy.brickRectAt(t));
      for (const t of copy.steelIndicesIn(lookup(mbr))) {
        rects.push(copy.steelRectAt(t));
        if (!bySpread && TOP_EAGLE_CELLS.has(t)) hit = true;
      }
      if (b.x <= 0 || b.x + BULLET_SIZE >= FIELD_SIZE || b.y <= 0 || b.y + BULLET_SIZE >= FIELD_SIZE) rects.push(border);
      return rects;
    });
    if (hit) return tick;
    bullets.forEach((b, i) => {
      if (found[i].length === 0) return;
      b.dead = true;
      Object.assign(b, explosionPosFromRects(b, found[i]));
      const spread = spreadBullet(b);
      copy.removeBricks(copy.brickIndicesIn(spread));
      if (b.power >= STEEL_POWER) copy.removeSteels(copy.steelIndicesIn(spread));
      if (bySpread && testCollide(box3, spread)) hit = true;
    });
    if (hit) return tick;
    bullets = bullets.filter((b) => !b.dead);
  }
  return null;
}
function shotClock(game, turn, stepMs, mirrored) {
  return (tank2, at, face, base) => shootTicks(game, tank2, turn ? turned(at) : at, turn ? FLIP[face] : face, base === TOP_EAGLE !== turn ? 1 : 0, stepMs, mirrored);
}
function baseShots(map, tanks, tank2, base, stepMs, clock = null) {
  const found = [];
  const perTick = moveSpeed(tank2) * stepMs;
  for (const drive of DIRECTIONS6) {
    const { axis, delta } = getDirectionInfo(drive);
    const from = turnedPosition(tank2, drive);
    const turn = tank2.direction === drive ? 0 : 1;
    for (let step2 = 1; ; step2 += 1) {
      const target = round8(from[axis]) + delta * 8 * step2;
      const amount = target - from[axis];
      if (!canSlide(map, tanks, tank2, from, axis, amount)) break;
      const at = { ...from, [axis]: target };
      for (const face of DIRECTIONS6) {
        if (!isPerpendicular(face, drive)) continue;
        const lane = view(map, tanks, tank2, at, face);
        if (lane.kind !== "steel" || !testCollide(laneStrip(at, face, lane.distance, lane.distance + 4), base, -EPS5)) continue;
        found.push({
          drive,
          distance: Math.round(Math.abs(amount) * 100) / 100,
          ticks: turn + Math.ceil(Math.abs(amount) / perTick - EPS5) + 1,
          face,
          x: at.x,
          y: at.y,
          bricks: lane.bricks,
          shot: lane.distance,
          intoLineOf: inLineOf(map, tanks, box(at))
        });
      }
    }
  }
  const kept = [];
  if (clock != null) {
    const timed = found.flatMap((s) => {
      const shoot = clock(tank2, s, s.face, base);
      return shoot == null ? [] : [{ ...s, shootTicks: shoot }];
    });
    timed.sort((a, b) => a.ticks + a.shootTicks - (b.ticks + b.shootTicks) || a.ticks - b.ticks);
    for (const spot of timed) if (kept.length === 0 || spot.ticks < kept[kept.length - 1].ticks) kept.push(spot);
    return kept;
  }
  found.sort((a, b) => a.ticks - b.ticks || a.bricks - b.bricks);
  for (const spot of found) if (kept.length === 0 || spot.bricks < kept[kept.length - 1].bricks) kept.push(spot);
  return kept;
}
function baseRoute(map, tank2, base, stepMs, dig = false, own = null, clock = null) {
  const search = routeSearch(map, tank2, stepMs, dig, own);
  const reload = Math.ceil(bulletInterval(tank2) / stepMs - EPS5);
  let best = null;
  let bestScore = Infinity;
  const candidates2 = [];
  for (let state = 0; state < search.states; state += 1) {
    if (search.cost[state] === Infinity) continue;
    const at = search.at(Math.floor(state / 4));
    for (const face of DIRECTIONS6) {
      const vertical = face === "up" || face === "down";
      if (vertical ? Math.abs(at.x - base.x) > TANK_SIZE : Math.abs(at.y - base.y) > TANK_SIZE) continue;
      if (face === "up" && at.y < base.y || face === "down" && at.y > base.y) continue;
      if (face === "left" && at.x < base.x || face === "right" && at.x > base.x) continue;
      const lane = view(map, [], tank2, at, face);
      if (lane.kind !== "steel" || !testCollide(laneStrip(at, face, lane.distance, lane.distance + 4), base, -EPS5)) continue;
      const legs = search.route(state, 0);
      const ticks = search.ticks(legs) + (DIRECTIONS6[state % 4] === face ? 0 : 1);
      if (clock != null) {
        const flight = Math.floor(lane.distance / (bulletSpeed(tank2) * stepMs));
        candidates2.push({ legs, at, face, lane, ticks, least: ticks + Math.max(lane.bricks * reload, flight) });
        continue;
      }
      const score = ticks + lane.bricks * reload;
      if (score < bestScore - EPS5 || Math.abs(score - bestScore) <= EPS5 && best != null && legs.length < best.legs.length) {
        bestScore = score;
        best = { legs, x: at.x, y: at.y, face, bricks: lane.bricks, shot: lane.distance, ticks, shootTicks: lane.bricks * reload };
      }
    }
  }
  candidates2.sort((a, b) => a.least - b.least);
  for (const { legs, at, face, lane, ticks, least } of candidates2) {
    if (least > bestScore + EPS5) break;
    const shoot = clock(tank2, at, face, base);
    if (shoot == null) continue;
    const score = ticks + shoot;
    if (score < bestScore - EPS5 || Math.abs(score - bestScore) <= EPS5 && best != null && legs.length < best.legs.length) {
      bestScore = score;
      best = { legs, x: at.x, y: at.y, face, bricks: lane.bricks, shot: lane.distance, ticks, shootTicks: shoot };
    }
  }
  return best;
}
function versusView(obs, scene, viewer, owners, broken, stepMs, game = "duel", routes = false, hitTimes = false, mirrored = false) {
  const turn = viewer === 1;
  const other = 1 - viewer;
  const rel = (slot) => slot === viewer ? 0 : 1;
  const at = (p2, size) => turn ? { ...p2, ...turned(p2, size) } : p2;
  const facing = (d) => turn ? FLIP[d] : d;
  const map = viewMap(scene.map, turn, game);
  const clock = hitTimes && game === "duel" ? shotClock(scene.map, turn, stepMs, mirrored) : null;
  const live = (slot) => {
    const id = obs.players[slot].tankId;
    const tank2 = scene.tanks.find((t) => t.tankId === id && t.alive);
    return tank2 == null ? null : turn ? turnedTank(tank2) : tank2;
  };
  const me = live(viewer);
  const them = live(other);
  const bullets = scene.bullets.filter((b) => !b.dead).map((b) => turn ? turnedBullet(b) : b);
  const byPlace = (a, b) => a.y - b.y || a.x - b.x;
  const powerUps = scene.powerUps.filter((p2) => !p2.dead).map((p2) => turn ? turnedPowerUp(p2) : p2).sort(byPlace);
  const bulletsFor = (slot) => bullets.map((b) => as(b, owners.get(b.tankId) === slot ? "player" : "bot"));
  const hints = /* @__PURE__ */ new Map();
  const nothingFirst = (mine, theirs) => !mine.some((r) => theirs == null || !theirs.some((o) => o.x === r.x && o.y === r.y && o.ticks <= r.ticks));
  if (me != null) {
    const tanks2 = them == null ? [me] : [me, as(them, "bot")];
    hints.set(me.tankId, {
      sight: sightOf(map, tanks2, me, clock),
      threats: threatsTo(map, tanks2, bulletsFor(viewer), me, stepMs),
      shots: shotSpots(map, tanks2, me, stepMs),
      drives: driveViews(map, tanks2, me),
      // The race's routes may shoot through brick (most of its power-ups have some under them).
      pickups: pickupRoutes(map, me, powerUps, stepMs, game === "collect"),
      // The race: the same routes from the tank's start, where a hit sends it.
      ...game === "collect" ? { pickupsFromStart: pickupRoutes(map, atStart(me, VIEW_SPAWNS[0], "up"), powerUps, stepMs, true) } : {},
      ...game === "duel" ? {
        baseShots: baseShots(map, tanks2, me, TOP_EAGLE, stepMs, clock),
        ...routes ? { baseRoute: baseRoute(map, me, TOP_EAGLE, stepMs, true, BOTTOM_EAGLE, clock) } : {}
      } : {}
    });
  }
  if (them != null) {
    const tanks2 = me == null ? [them] : [them, as(me, "bot")];
    const sight = sightOf(map, tanks2, them, clock, "yours");
    const aim = { ...sight[them.direction] };
    if (me != null && aim.kind === "bot") {
      const cross = getDirectionInfo(them.direction).axis === "x" ? "y" : "x";
      aim.dodges = dodges(map, [me, as(them, "bot")], me, cross, them[cross] + BULLET_OFFSET, stepMs);
    }
    hints.set(them.tankId, {
      sight,
      aim,
      threats: threatsTo(map, tanks2, bulletsFor(other), them, stepMs),
      pickups: pickupRoutes(map, them, powerUps, stepMs, game === "collect"),
      ...game === "collect" ? { pickupsFromStart: pickupRoutes(map, atStart(them, VIEW_SPAWNS[1], "down"), powerUps, stepMs, true) } : {},
      ...game === "duel" ? {
        baseShots: baseShots(map, tanks2, them, BOTTOM_EAGLE, stepMs, clock),
        ...routes ? { baseRoute: baseRoute(map, them, BOTTOM_EAGLE, stepMs, true, TOP_EAGLE, clock) } : {}
      } : {}
    });
  }
  if (game === "collect" && me != null) {
    const mine = hints.get(me.tankId);
    const theirs = them == null ? null : hints.get(them.tankId).pickups ?? [];
    if (nothingFirst(mine.pickups ?? [], theirs)) mine.waiting = waitingSpot(scene, viewer, map, me, stepMs);
  }
  const order = (t) => t.player == null ? 2 : rel(t.player);
  const tanks = [...obs.tanks].sort((a, b) => order(a) - order(b)).map((t) => {
    const { sight: _s, threats: _t, shots: _h, drives: _d, pickups: _p, guards: _g, aim: _a, ...plain } = t;
    return {
      ...plain,
      ...at(t),
      direction: facing(t.direction),
      intent: null,
      player: t.player == null ? null : rel(t.player),
      ...hints.get(t.id)
    };
  });
  const bulletViews = obs.bullets.map((b) => {
    const slot = owners.get(b.tankId);
    return { ...b, ...at(b, BULLET_SIZE), direction: facing(b.direction), ...slot == null ? {} : { owner: rel(slot) } };
  });
  if (mirrored) bulletViews.sort(byPlace);
  const players = [viewer, other].map((slot, i) => {
    const p2 = obs.players[slot];
    if (p2.spawn == null) return { ...p2 };
    const spawn = VIEW_SPAWNS[i];
    const rival = i === 0 ? them : me;
    const aimedBy = [];
    if (rival != null) {
      const lane = view(map, [ghost(spawn)], rival, rival, rival.direction);
      if (lane.kind === "bot" && lane.tankId === -1) aimedBy.push({ tankId: rival.tankId, distance: lane.distance, bricks: lane.bricks });
    }
    const sight = spawnSight(map, rival == null ? [] : [as(rival, "bot")], spawn);
    return { ...p2, spawn: { ...spawn, reappearIn: p2.spawn.reappearIn, sight, aimedBy } };
  });
  return {
    ...obs,
    players,
    tanks,
    bullets: bulletViews,
    // A power-up taken this tick is still in the snapshot until the next tick removes it.
    powerUps: obs.powerUps.filter((p2) => scene.powerUps.some((u) => !u.dead && u.x === p2.x && u.y === p2.y)).map((p2) => at(p2)).sort(byPlace),
    // In reading order, as the power-ups, so a pair appearing at once is listed alike in both views.
    spawning: obs.spawning.map((s) => at(s)).sort(byPlace),
    ...game === "duel" ? {
      eagle: { x: BOTTOM_EAGLE.x, y: BOTTOM_EAGLE.y, broken: broken[viewer] },
      topEagle: { x: TOP_EAGLE.x, y: TOP_EAGLE.y, broken: broken[other] }
    } : { eagle: null, collected: [obs.collected?.[viewer] ?? 0, obs.collected?.[other] ?? 0] },
    terrain: terrainSnapshot(map),
    text: void 0,
    views: void 0
  };
}

// src/arena.ts
var START_GAPS = [96, 80, 64, 48, 32, 16];
var RESPAWN_GAP_PX = 48;
var GRID = 8;
var SEED_STARTS = 687690;
var SEED_RESPAWN = 369139;
var box2 = (p2) => ({ x: p2.x, y: p2.y, width: TANK_SIZE, height: TANK_SIZE });
var apart = (a, b) => Math.max(Math.abs(a.x - b.x), Math.abs(a.y - b.y));
function fits(map, p2) {
  const r = box2(p2);
  if (map.collideBrick(r, -0.02) || map.collideSteel(r, -0.02) || map.collideRiver(r, -0.02)) return false;
  for (let y = p2.y + 4; y < p2.y + TANK_SIZE; y += GRID) {
    for (let x = p2.x + 4; x < p2.x + TANK_SIZE; x += GRID) {
      if (map.isSnowAt(x, y)) return false;
    }
  }
  const e2 = map.eagle;
  return e2 == null || apart(p2, e2) >= TANK_SIZE;
}
function arenaSpots(map) {
  const key = (x, y) => y * FIELD_SIZE + x;
  const passable = /* @__PURE__ */ new Map();
  for (let y = 0; y <= FIELD_SIZE - TANK_SIZE; y += GRID) {
    for (let x = 0; x <= FIELD_SIZE - TANK_SIZE; x += GRID) {
      const r = box2({ x, y });
      if (!map.collideSteel(r, -0.02) && !map.collideRiver(r, -0.02)) passable.set(key(x, y), { x, y });
    }
  }
  const seen = /* @__PURE__ */ new Set();
  let largest = [];
  for (const [start, first] of passable) {
    if (seen.has(start)) continue;
    const area = [];
    const queue = [first];
    seen.add(start);
    while (queue.length > 0) {
      const p2 = queue.pop();
      area.push(p2);
      for (const [dx, dy] of [[GRID, 0], [-GRID, 0], [0, GRID], [0, -GRID]]) {
        const k = key(p2.x + dx, p2.y + dy);
        const q = passable.get(k);
        if (q != null && !seen.has(k)) {
          seen.add(k);
          queue.push(q);
        }
      }
    }
    if (area.length > largest.length) largest = area;
  }
  return largest.filter((p2) => fits(map, p2));
}
function shuffled(items, random) {
  const out2 = [...items];
  for (let i = out2.length - 1; i > 0; i -= 1) {
    const j = Math.floor(random() * (i + 1));
    [out2[i], out2[j]] = [out2[j], out2[i]];
  }
  return out2;
}
function randomStarts(map, n, seed2) {
  const spots = arenaSpots(map);
  for (const gap of START_GAPS) {
    const order = shuffled(spots, seededRandom((seed2 ^ SEED_STARTS) >>> 0));
    const chosen = [];
    for (const p2 of order) {
      if (chosen.every((q) => apart(p2, q) >= gap)) chosen.push(p2);
      if (chosen.length === n) return chosen;
    }
  }
  throw new Error(`this map has no room for ${n} tanks`);
}
function faceMiddle(p2) {
  const mid = (FIELD_SIZE - TANK_SIZE) / 2;
  const dx = mid - p2.x;
  const dy = mid - p2.y;
  if (Math.abs(dx) > Math.abs(dy)) return dx > 0 ? "right" : "left";
  return dy >= 0 ? "down" : "up";
}
function clearLine(map, a, b) {
  const overlapX = Math.abs(a.x - b.x) < TANK_SIZE;
  const overlapY = Math.abs(a.y - b.y) < TANK_SIZE;
  if (!overlapX && !overlapY) return false;
  const between2 = overlapX ? { x: Math.max(a.x, b.x), y: Math.min(a.y, b.y) + TANK_SIZE, width: TANK_SIZE - Math.abs(a.x - b.x), height: Math.abs(a.y - b.y) - TANK_SIZE } : { x: Math.min(a.x, b.x) + TANK_SIZE, y: Math.max(a.y, b.y), width: Math.abs(a.x - b.x) - TANK_SIZE, height: TANK_SIZE - Math.abs(a.y - b.y) };
  if (between2.width <= 0 || between2.height <= 0) return true;
  return !map.collideBrick(between2, -0.02) && !map.collideSteel(between2, -0.02);
}
function safeSpot(map, others, random) {
  const spots = shuffled(arenaSpots(map), random);
  const clear = (p2) => others.every((q) => apart(p2, q) >= TANK_SIZE);
  const far = (p2) => others.every((q) => apart(p2, q) >= RESPAWN_GAP_PX);
  const hidden = (p2) => others.every((q) => !clearLine(map, p2, q));
  return spots.find((p2) => clear(p2) && far(p2) && hidden(p2)) ?? spots.find((p2) => clear(p2) && far(p2)) ?? spots.find(clear) ?? spots[0];
}
function applyArenaRules(scene, options, seed2) {
  const s = scene;
  const n = s.players.length;
  const { teams, lives = 3, starts: startKind = "random", respawn = "random", eagles = false, rotation = 0 } = options;
  const engineSpawn = s.spawnPlayer.bind(s);
  const engineHit = s.applyHit.bind(s);
  if (eagles) {
    turnTerrain(scene.map, "duel");
    applyVersusRules(scene, "duel", "respawn", false, false);
  } else {
    if (startKind === "sides") turnTerrain(scene.map, "collect");
    scene.map.eagle = null;
    scene.map.version += 1;
  }
  s.borrowLives = () => {
  };
  s.judge = () => {
  };
  let starts;
  if (startKind === "sides") {
    const seats = [PLAYER_SPAWN_POS.player1, PLAYER_SPAWN_POS.player2];
    const used = [0, 0];
    starts = teams.map((team) => {
      const seat = seats[used[team]++];
      return team === 0 ? seat : turned(seat);
    });
  } else {
    const spots = randomStarts(scene.map, n, seed2);
    starts = spots.map((_, i) => spots[(i + rotation) % n]);
  }
  const facing = (slot, p2) => startKind === "sides" ? teams[slot] === 0 ? "up" : "down" : faceMiddle(p2);
  const state = {
    teams: [...teams],
    kills: teams.map(() => teams.map(() => 0)),
    deaths: teams.map(() => 0),
    freezes: teams.map(() => 0),
    starts,
    owners: /* @__PURE__ */ new Map()
  };
  const streams = teams.map((_, i) => seededRandom((seed2 ^ SEED_RESPAWN ^ Math.imul(i + 1, 2654435761)) >>> 0));
  s.players.forEach((p2, i) => {
    p2.state.lives = lives;
    p2.state.spawnPos = starts[i];
  });
  const firstSpawn = teams.map(() => true);
  s.spawnPlayer = (slot) => {
    const p2 = slot;
    const i = s.players.indexOf(p2);
    if (!firstSpawn[i] && respawn === "random") {
      const others = s.players.flatMap((o) => {
        const t = o === p2 ? null : o.tank ?? o.flicker?.tank ?? null;
        return t != null && t.alive ? [{ x: t.x, y: t.y }] : [];
      });
      p2.state.spawnPos = safeSpot(scene.map, others, streams[i]);
    }
    firstSpawn[i] = false;
    engineSpawn(slot);
    if (p2.flicker != null) {
      p2.flicker.tank.direction = facing(i, p2.state.spawnPos);
      state.owners.set(p2.flicker.tank.tankId, i);
    }
  };
  s.applyHit = (hit) => {
    if (hit.bullet.side !== "player" || hit.target.side !== "player") return engineHit(hit);
    const from = state.owners.get(hit.bullet.tankId);
    const to = state.owners.get(hit.target.tankId);
    if (from == null || to == null || !hit.target.alive || from === to) return void 0;
    if (teams[from] === teams[to]) {
      state.freezes[from] += 1;
      return engineHit(hit);
    }
    const slot = s.players.find((p2) => p2.tank === hit.target);
    if (slot == null) return void 0;
    s.killPlayer(slot);
    state.kills[from][to] += 1;
    state.deaths[to] += 1;
    s.killInfo[from].basic += 1;
    return void 0;
  };
  return state;
}
var isOut = (p2) => p2.tank == null && p2.flicker == null && p2.state.lives <= 0 && p2.respawnTimer <= 0;
function arenaResult(scene, options) {
  const players = scene.players;
  const left2 = new Set(options.teams.filter((_, i) => !isOut(players[i])));
  if (options.eagles) {
    const lost0 = scene.map.eagleBroken || !left2.has(0);
    const lost1 = hitTopEagle(scene) || !left2.has(1);
    if (lost0 && lost1) return "draw";
    if (lost0) return "team1";
    if (lost1) return "team0";
    return null;
  }
  if (left2.size === 0) return "draw";
  if (left2.size > 1) return null;
  if (new Set(options.teams).size === 2) return left2.has(0) ? "team0" : "team1";
  return "last_standing";
}
function as2(t, side) {
  return Object.assign(Object.create(t), { side });
}
var enemy = (t) => Object.assign(as2(t, "bot"), { frozenTimeout: 0 });
function tankInWay(bullet, me, live) {
  const { axis, delta } = getDirectionInfo(bullet.direction);
  const [lo, hi] = delta > 0 ? [bullet[axis] + BULLET_SIZE, me[axis]] : [me[axis] + TANK_SIZE, bullet[axis]];
  if (hi <= lo) return null;
  const between2 = axis === "x" ? { x: lo, y: bullet.y, width: hi - lo, height: BULLET_SIZE } : { x: bullet.x, y: lo, width: BULLET_SIZE, height: hi - lo };
  const hit = live.filter((t) => t !== me && t.tankId !== bullet.tankId && testCollide({ x: t.x, y: t.y, width: TANK_SIZE, height: TANK_SIZE }, between2, -0.01)).sort((a, b) => delta > 0 ? a[axis] - b[axis] : b[axis] - a[axis]);
  return hit[0]?.tankId ?? null;
}
function arenaView(obs, scene, viewer, state, stepMs) {
  const { teams, owners } = state;
  const live = scene.tanks.filter((t) => t.alive && t.side === "player" && owners.has(t.tankId));
  const me = live.find((t) => owners.get(t.tankId) === viewer) ?? null;
  const hostile = (t) => teams[owners.get(t.tankId)] !== teams[viewer];
  const hints = /* @__PURE__ */ new Map();
  if (me != null) {
    const tanks2 = live.map((t) => hostile(t) ? enemy(t) : t);
    const bullets = scene.bullets.filter((b) => !b.dead).map((b) => as2(b, teams[owners.get(b.tankId) ?? viewer] !== teams[viewer] ? "bot" : "player"));
    hints.set(me.tankId, {
      sight: playerSight(scene.map, tanks2, me),
      threats: threatsTo(scene.map, tanks2, bullets, me, stepMs).map((threat) => {
        const bullet = scene.bullets.find((b) => b.bulletId === threat.bulletId);
        return { ...threat, inWay: bullet == null ? null : tankInWay(bullet, me, live) };
      }),
      shots: shotSpots(scene.map, tanks2, me, stepMs, FIELD_SIZE),
      // A model can fire at any range, so a line of fire runs as far as its first wall, not just where a computer enemy fires often.
      drives: driveViews(scene.map, tanks2, me, FIELD_SIZE)
    });
  }
  for (const t of live) {
    if (t === me) continue;
    const mine = teams[owners.get(t.tankId)];
    const seen = live.map((o) => o === t || teams[owners.get(o.tankId)] === mine ? o : enemy(o));
    const aim = { ...playerSight(scene.map, seen, t)[t.direction] };
    if (me != null && hostile(t) && aim.kind === "bot" && aim.tankId === me.tankId) {
      const cross = getDirectionInfo(t.direction).axis === "x" ? "y" : "x";
      aim.dodges = dodges(scene.map, live.map((o) => hostile(o) ? enemy(o) : o), me, cross, t[cross] + BULLET_OFFSET, stepMs);
    }
    hints.set(t.tankId, { aim });
  }
  const place = (o) => o.player === viewer ? 0 : 1;
  const tanks = [...obs.tanks].sort((a, b) => place(a) - place(b) || (a.player ?? 0) - (b.player ?? 0)).map((t) => ({ ...t, ...hints.get(t.id) }));
  return { ...obs, tanks, views: void 0, arena: obs.arena == null ? void 0 : { ...obs.arena, viewer } };
}

// src/rules.ts
function applyClassicRules(scene, rules) {
  const s = scene;
  const n = s.players.length;
  const state = { still: Array(n).fill(0), stillDeaths: Array(n).fill(0), pickupDeaths: Array(n).fill(0) };
  const last = Array(n).fill(null);
  const enginePickup = s.handlePickup.bind(s);
  s.handlePickup = () => {
    if (rules.stillLimit != null) {
      s.players.forEach((slot, i) => {
        const tank2 = slot.tank;
        if (tank2 == null || !tank2.alive) {
          state.still[i] = 0;
          return;
        }
        const before = last[i];
        const moved = before == null || before.tankId !== tank2.tankId || before.direction === tank2.direction && (before.x !== tank2.x || before.y !== tank2.y);
        state.still[i] = moved ? 0 : state.still[i] + 1;
        if (state.still[i] >= rules.stillLimit) {
          s.killPlayer(slot);
          state.still[i] = 0;
          state.stillDeaths[i] += 1;
        }
      });
    }
    if (rules.powerUpsHurt) {
      for (const p2 of s.powerUps) {
        if (p2.dead) continue;
        const i = s.players.findIndex((slot) => slot.tank != null && slot.tank.alive && testCollide(p2.rect(), slot.tank.rect()));
        if (i === -1) continue;
        p2.dead = true;
        s.killPlayer(s.players[i]);
        state.pickupDeaths[i] += 1;
      }
    } else {
      enginePickup();
    }
    s.players.forEach((slot, i) => {
      const tank2 = slot.tank ?? slot.flicker?.tank ?? null;
      last[i] = tank2 == null ? null : { tankId: tank2.tankId, x: tank2.x, y: tank2.y, direction: tank2.direction };
    });
  };
  return state;
}

// src/armorpair.ts
function applyArmorPair(scene, frames) {
  const s = scene;
  const engineApplyHit = Object.getPrototypeOf(s).applyHit;
  if (typeof engineApplyHit !== "function") throw new Error("the engine has no applyHit to wrap");
  s.armorPairFrames = frames;
  s.armorPairKills = s.players.map(() => 0);
  s.applyHit = function armorPairHit(hit) {
    const target = hit.target;
    if (target.alive && hit.bullet.side === "player" && target.side === "bot" && target.level === "armor") {
      const shooter = this.players.findIndex((p2) => p2.tank != null && p2.tank.tankId === hit.bullet.tankId);
      const frame2 = Math.round(this.time / STEP_MS);
      const last = target.armorPairLast;
      if (shooter >= 0 && last != null && last.slot !== shooter && frame2 - last.frame <= this.armorPairFrames) {
        target.hp = 1;
        target.armorPairLast = null;
        this.armorPairKills[shooter] += 1;
      } else {
        if (shooter >= 0) target.armorPairLast = { slot: shooter, frame: frame2 };
        target.hp += 1;
      }
    }
    engineApplyHit.call(this, hit);
  };
}

// src/eagleopen.ts
var EAGLE_SIDES = ["top", "left", "right"];
function sideRect(eagle, side) {
  if (side === "top") return { x: eagle.x, y: eagle.y - 8, width: 15, height: 7 };
  if (side === "left") return { x: eagle.x - 8, y: eagle.y, width: 7, height: 15 };
  return { x: eagle.x + 16, y: eagle.y, width: 7, height: 15 };
}
function clearOpenSides(map) {
  for (const r of map.eagleOpenRects) {
    for (const t of map.rangeIndices(N_MAP.BRICK, ITEM_SIZE_MAP.BRICK, r)) map.bricks[t] = false;
    for (const t of map.rangeIndices(N_MAP.STEEL, ITEM_SIZE_MAP.STEEL, r)) map.steels[t] = false;
  }
  map.version += 1;
}
function openEagleWall(scene, sides) {
  const map = scene.map;
  if (map == null || map.eagle == null) throw new Error("the stage has no eagle");
  const engineShovel = Object.getPrototypeOf(map).shovelConvert;
  if (typeof engineShovel !== "function") throw new Error("the engine has no shovelConvert to wrap");
  map.eagleOpenRects = sides.map((side) => sideRect(map.eagle, side));
  map.shovelConvert = function eagleOpenShovel(mode, excludes) {
    engineShovel.call(this, mode, excludes);
    clearOpenSides(this);
  };
  clearOpenSides(map);
}
function eagleSides(value) {
  if (!Array.isArray(value) || value.length === 0) throw new Error("eagleOpen must be a non-empty list of sides");
  for (const side of value) {
    if (!EAGLE_SIDES.includes(side)) throw new Error(`eagleOpen: unknown side ${JSON.stringify(side)}; use top, left or right`);
  }
  if (new Set(value).size !== value.length) throw new Error("eagleOpen: a side is listed twice");
  return [...value];
}

// src/env.ts
var DEFAULT_TICKS_PER_STEP = 4;
var DEFAULT_MAX_TICKS = 36e3;
var MAX_RESET_TICKS = 2e3;
var COLORS = ["yellow", "green", "silver", "red"];
var SPAWNS = [PLAYER_SPAWN_POS.player1, PLAYER_SPAWN_POS.player2];
var DIRECTIONS7 = ["up", "down", "left", "right"];
var MOVES = [...DIRECTIONS7, "stop"];
function agentControl(index) {
  const prefix = `Agent${index + 1}`;
  return {
    up: `${prefix}Up`,
    down: `${prefix}Down`,
    left: `${prefix}Left`,
    right: `${prefix}Right`,
    fire: `${prefix}Fire`
  };
}
function resolveStage(stage2) {
  if (stage2 == null) return STAGES[0];
  if (typeof stage2 === "object") return stage2;
  const found = findStage(String(stage2));
  if (found == null) {
    throw new Error(`unknown stage ${JSON.stringify(stage2)}; built-in stages are '1'\u2013'${STAGES.length}'`);
  }
  return found;
}
function positiveInteger(value, name) {
  if (typeof value !== "number" || !Number.isInteger(value) || value < 1) {
    throw new Error(`${name} must be a positive integer, got ${JSON.stringify(value)}`);
  }
  return value;
}
function emptyKills() {
  return { basic: 0, fast: 0, power: 0, armor: 0 };
}
var round2 = (v) => Math.round(v * 1e3) / 1e3;
var BattleCityEnv = class {
  session = null;
  input = new InputManager();
  pilots = [];
  ticksPerStep = DEFAULT_TICKS_PER_STEP;
  maxTicks = DEFAULT_MAX_TICKS;
  withText = true;
  result = null;
  versus = false;
  versusGame = "duel";
  collectHit = "respawn";
  baseRoutes = false;
  hitTimes = false;
  mirrored = false;
  fairPickups = false;
  /** Arena mode: its options and its running state. */
  arena = null;
  arenaState = null;
  /** Versus mode: a bullet has hit P2's eagle. */
  topEagleHit = false;
  /** Versus mode: the power-up pairs' own randomness, and the game time (ms) the last pair was due. */
  versusRandom = Math.random;
  lastPairAt = 0;
  /** Versus mode: the player slot of every player tank id seen, so a bullet keeps its owner after its tank is gone. */
  owners = /* @__PURE__ */ new Map();
  /** Player slots that asked to turn in place this step, with the direction to tap. */
  faceTaps = /* @__PURE__ */ new Map();
  /** Player slots driving a set distance: the direction, and the target coordinate once known. */
  driveGoals = /* @__PURE__ */ new Map();
  /** Turns started by a drive goal that ended mid-step: keys to let go of after the next tick. */
  lateTaps = /* @__PURE__ */ new Map();
  /** Tanks whose position changed during the last tick: what a viewer sees moving. */
  moved = /* @__PURE__ */ new Set();
  /** Battle time (ms) each player slot was last destroyed, for the reappear countdown. */
  diedAt = [];
  /** The limited-bullets rule: bullets each player slot has left; null when the rule is off. */
  ammo = null;
  /** The limited-bullets rule's one bullet an action (fireOnce), and which player slots have fired since their last action. */
  fireOnce = false;
  firedThisAction = [];
  /** Standing still costs a life and power-ups hurt (rules.ts): the options, and the state the scene's hook keeps. */
  classicRules = { stillLimit: null, powerUpsHurt: false };
  ruleState = null;
  armorPair = null;
  eagleOpen = null;
  /** The step between beginStep() and finishStep(). */
  pending = null;
  reset(options = {}) {
    const pilots = options.players ?? ["agent"];
    this.arena = options.arena ?? null;
    this.arenaState = null;
    if (this.arena != null) {
      const { teams, eagles, starts } = this.arena;
      if (options.versus) throw new Error("arena and versus are different modes");
      if (!Array.isArray(pilots) || pilots.length < 2 || pilots.length > 7 || pilots.some((p2) => p2 !== "agent")) {
        throw new Error('arena mode needs 2 to 7 players, all "agent"');
      }
      if (!Array.isArray(teams) || teams.length !== pilots.length) throw new Error("arena.teams needs one team per player");
      if (starts === "sides" && teams.some((t) => t !== 0 && t !== 1)) throw new Error('arena starts "sides" needs teams 0 and 1');
      if (eagles && starts !== "sides") throw new Error('arena eagles need starts "sides"');
    } else if (!Array.isArray(pilots) || pilots.length < 1 || pilots.length > 2) {
      throw new Error('players must list 1 or 2 pilots, e.g. ["agent"] or ["agent", "autopilot"]');
    }
    for (const pilot of pilots) {
      if (pilot !== "agent" && pilot !== "autopilot") {
        throw new Error(`unknown pilot ${JSON.stringify(pilot)}; use "agent" or "autopilot"`);
      }
    }
    const seed2 = options.seed ?? 0;
    if (!Number.isInteger(seed2)) throw new Error(`seed must be an integer, got ${JSON.stringify(seed2)}`);
    this.ticksPerStep = positiveInteger(options.ticksPerStep ?? DEFAULT_TICKS_PER_STEP, "ticksPerStep");
    this.maxTicks = positiveInteger(options.maxTicks ?? DEFAULT_MAX_TICKS, "maxTicks");
    this.withText = options.text ?? true;
    this.versus = options.versus ?? false;
    this.versusGame = options.versusGame ?? "duel";
    this.collectHit = options.collectHit ?? "respawn";
    this.baseRoutes = options.baseRoutes === true;
    this.hitTimes = options.hitTimes === true;
    this.mirrored = options.mirrored === true;
    this.fairPickups = options.fairPickups === true;
    if (this.versusGame !== "duel" && this.versusGame !== "collect") throw new Error(`unknown versus game ${JSON.stringify(this.versusGame)}`);
    if (this.collectHit !== "respawn" && this.collectHit !== "freeze") throw new Error(`unknown collect hit ${JSON.stringify(this.collectHit)}`);
    this.topEagleHit = false;
    this.versusRandom = seededRandom(seed2 ^ 24301);
    this.lastPairAt = this.versusGame === "collect" ? -COLLECT_PAIR_MS : 0;
    this.owners.clear();
    if (this.versus && (pilots.length !== 2 || pilots.some((p2) => p2 !== "agent"))) {
      throw new Error('versus mode needs players ["agent", "agent"]');
    }
    if (options.ammo != null && (this.versus || this.arena != null)) throw new Error("the limited-bullets rule is for the classic game");
    const ammo = options.ammo == null ? null : positiveInteger(options.ammo, "ammo");
    if (options.fireOnce != null && typeof options.fireOnce !== "boolean") throw new Error("fireOnce must be true or false");
    if (options.fireOnce === true && ammo == null) throw new Error("fireOnce goes with the limited-bullets rule (ammo)");
    this.fireOnce = options.fireOnce === true;
    if (options.powerUpsHurt != null && typeof options.powerUpsHurt !== "boolean") throw new Error("powerUpsHurt must be true or false");
    this.classicRules = {
      stillLimit: options.stillLimit == null ? null : positiveInteger(options.stillLimit, "stillLimit"),
      powerUpsHurt: options.powerUpsHurt === true
    };
    const classic = this.classicRules.stillLimit != null || this.classicRules.powerUpsHurt;
    if (classic && (this.versus || this.arena != null)) throw new Error("standing still and power-ups hurt are rules of the classic game");
    if (classic && pilots.some((p2) => p2 !== "agent")) throw new Error("standing still and power-ups hurt are for agent players only");
    this.ruleState = null;
    this.armorPair = options.armorPair == null ? null : positiveInteger(options.armorPair, "armorPair");
    if (this.armorPair != null && (this.versus || this.arena != null)) throw new Error("armor needs both tanks is a rule of the classic game");
    if (this.armorPair != null && (pilots.length !== 2 || pilots.some((p2) => p2 !== "agent"))) {
      throw new Error('armor needs both tanks needs players ["agent", "agent"]');
    }
    this.eagleOpen = options.eagleOpen == null ? null : eagleSides(options.eagleOpen);
    if (this.eagleOpen != null && (this.versus || this.arena != null)) throw new Error("the eagle's open wall is a rule of the classic game");
    const stage2 = this.versus || this.arena != null ? { ...resolveStage(options.stage), bots: [] } : resolveStage(options.stage);
    resetTankIds();
    resetBulletIds();
    this.pilots = [...pilots];
    this.diedAt = pilots.map(() => null);
    this.ammo = ammo == null ? null : pilots.map(() => ammo);
    this.firedThisAction = pilots.map(() => false);
    this.moved = /* @__PURE__ */ new Set();
    this.pending = null;
    this.result = null;
    this.input = new InputManager();
    this.driveGoals.clear();
    this.lateTaps.clear();
    const configs = pilots.map((_, i) => ({
      control: agentControl(i),
      color: COLORS[i % COLORS.length],
      // Arena rules set the real starts once the map exists.
      spawnPos: this.versus ? VERSUS_SPAWNS[i] : SPAWNS[i] ?? SPAWNS[0]
    }));
    const session = new GameSession([stage2], 0, configs, { play: () => {
    } }, {
      autopilot: false,
      random: seededRandom(seed2)
    });
    pilots.forEach((pilot, i) => {
      if (pilot === "autopilot") session.players[i].pilot = "autopilot";
    });
    this.session = session;
    let versusReady = !this.versus;
    let arenaReady = this.arena == null;
    let rulesReady = !classic;
    let armorReady = this.armorPair == null;
    let wallReady = this.eagleOpen == null;
    for (let t = 0; !this.allSpawned(); t += 1) {
      if (t >= MAX_RESET_TICKS) throw new Error("stage never reached a playable state");
      this.tick();
      if (!rulesReady && session.scene != null) {
        if (session.phase === "playing") throw new Error("the rules came too late: the scene had started");
        this.ruleState = applyClassicRules(session.scene, this.classicRules);
        rulesReady = true;
      }
      if (!armorReady && session.scene != null) {
        if (session.phase === "playing") throw new Error("the armor rule came too late: the scene had started");
        applyArmorPair(session.scene, this.armorPair);
        armorReady = true;
      }
      if (!wallReady && session.scene != null) {
        if (session.phase === "playing") throw new Error("the eagle's open wall came too late: the scene had started");
        openEagleWall(session.scene, this.eagleOpen);
        wallReady = true;
      }
      if (!versusReady && session.scene != null) {
        if (session.phase === "playing") throw new Error("versus rules came too late: the scene had started");
        turnTerrain(session.scene.map, this.versusGame);
        applyVersusRules(session.scene, this.versusGame, this.collectHit, this.mirrored, this.fairPickups);
        versusReady = true;
      }
      if (!arenaReady && session.scene != null) {
        if (session.phase === "playing") throw new Error("arena rules came too late: the scene had started");
        this.arenaState = applyArenaRules(session.scene, this.arena, seed2);
        arenaReady = true;
      }
    }
    if (this.versus && this.versusGame === "collect") {
      const scene = session.scene;
      updateCollectPowerUps(scene, this.versusRandom, this.lastPairAt);
      this.lastPairAt = scene.time;
    }
    return { observation: this.observe(), info: { stage: String(stage2.name) } };
  }
  /**
   * Apply one action per agent player, then run ticksPerStep ticks (or `ticks`, when given).
   * A null action leaves that player's keys exactly as they are, which is how a real-time driver
   * lets the game run on while the agent is still deciding.
   */
  step(actions = [], ticks) {
    this.beginStep(actions, ticks);
    while (!this.advance()) {
    }
    return this.finishStep();
  }
  /**
   * The current stage, for drawing it. The replay viewer renders it after every advance(), using
   * the same stepping code that played the game, so what it shows is what happened.
   */
  get scene() {
    return this.session?.scene ?? null;
  }
  /** Apply the actions for a step without running any ticks yet. Follow with advance() until it returns true. */
  beginStep(actions = [], ticks) {
    const session = this.session;
    if (session == null) throw new Error("call reset() before step()");
    if (this.result != null) throw new Error("episode is over; call reset()");
    if (this.pending != null) throw new Error("a step is already in progress");
    const agents = this.pilots.flatMap((pilot, i) => pilot === "agent" ? [i] : []);
    if (!Array.isArray(actions) || actions.length !== agents.length) {
      throw new Error(`expected ${agents.length} action(s), one per agent player, got ${JSON.stringify(actions)}`);
    }
    const limit = ticks == null ? this.ticksPerStep : positiveInteger(ticks, "ticks");
    this.faceTaps.clear();
    agents.forEach((slot, k) => {
      if (actions[k] != null) this.applyAction(slot, actions[k]);
    });
    const scene = session.scene;
    for (const [slot, direction] of this.faceTaps) {
      if (this.playerTank(slot)?.direction !== direction) this.input.keyDown(agentControl(slot)[direction]);
    }
    this.pending = {
      agents,
      before: session.players.map((p2, i) => ({ score: p2.score, kills: { ...scene.killInfo[i] } })),
      ruleDeaths: this.pilots.map((_, i) => ({ still: this.ruleState?.stillDeaths[i] ?? 0, pickup: this.ruleState?.pickupDeaths[i] ?? 0 })),
      deaths: this.pilots.map(() => 0),
      shots: this.pilots.map(() => 0),
      alive: this.pilots.map((_, i) => scene.controllable(i)),
      ticks: 0,
      limit
    };
  }
  /** Run one tick of the step in progress. Returns true once the step is complete. */
  advance() {
    const step2 = this.pending;
    if (step2 == null) throw new Error("call beginStep() before advance()");
    if (step2.ticks >= step2.limit || this.result != null) return true;
    const scene = this.session.scene;
    const tanks = this.pilots.map((_, i) => this.playerTank(i));
    const cooldowns = tanks.map((tank2) => tank2?.cooldown ?? 0);
    const positions = new Map(scene.tanks.map((tank2) => [tank2.tankId, [tank2.x, tank2.y]]));
    this.releaseReachedGoals();
    this.ammo?.forEach((left2, i) => {
      if (left2 <= 0 && this.pilots[i] === "agent") this.input.keyUp(agentControl(i).fire);
    });
    if (this.versus) {
      this.lastPairAt = this.versusGame === "collect" ? updateCollectPowerUps(scene, this.versusRandom, this.lastPairAt) : updateVersusPowerUps(scene, this.versusRandom, this.lastPairAt);
    }
    this.tick();
    this.moved = new Set(
      scene.tanks.filter((tank2) => {
        const at = positions.get(tank2.tankId);
        return at != null && (at[0] !== tank2.x || at[1] !== tank2.y);
      }).map((tank2) => tank2.tankId)
    );
    step2.ticks += 1;
    if (step2.ticks === 1) {
      for (const [slot, direction] of this.faceTaps) this.input.keyUp(agentControl(slot)[direction]);
    }
    tanks.forEach((tank2, i) => {
      if (tank2 != null && tank2.cooldown > 0 && tank2.cooldown > cooldowns[i]) {
        step2.shots[i] += 1;
        if (this.ammo != null) this.ammo[i] -= 1;
        if (this.fireOnce) {
          this.firedThisAction[i] = true;
          this.input.keyUp(agentControl(i).fire);
        }
      }
    });
    const now = this.pilots.map((_, i) => scene.controllable(i));
    now.forEach((isAlive, i) => {
      if (step2.alive[i] && !isAlive) {
        step2.deaths[i] += 1;
        this.diedAt[i] = scene.time;
      }
    });
    step2.alive = now;
    if (this.arena != null) {
      const outcome = arenaResult(scene, this.arena);
      if (outcome != null) this.result = outcome;
      else if (this.battleTick() >= this.maxTicks) this.result = "timeout";
    } else if (this.versus && this.versusGame === "collect") {
      if (this.battleTick() >= this.maxTicks) this.result = collectResult(scene);
    } else if (this.versus) {
      this.topEagleHit ||= hitTopEagle(scene);
      const outcome = versusResult(scene, this.topEagleHit);
      if (outcome != null) this.result = outcome;
      else if (this.battleTick() >= this.maxTicks) this.result = "timeout";
    } else if (scene.status !== "playing") {
      this.result = scene.status === "won" ? "won" : scene.loseReason ?? "dead";
    } else if (this.battleTick() >= this.maxTicks) {
      this.result = "timeout";
    } else if (this.ammo != null) {
      const spent = this.pilots.every((pilot, i) => pilot !== "agent" || this.ammo[i] <= 0 && !scene.bullets.some((b) => !b.dead && this.owners.get(b.tankId) === i));
      if (spent) this.result = "ammo";
    }
    return step2.ticks >= step2.limit || this.result != null;
  }
  /** Close the step in progress and report what happened during it. */
  finishStep() {
    const step2 = this.pending;
    if (step2 == null) throw new Error("call beginStep() before finishStep()");
    this.pending = null;
    const session = this.session;
    const scene = session.scene;
    const events = session.players.map((p2, i) => {
      const kills = emptyKills();
      for (const level of Object.keys(kills)) {
        kills[level] = scene.killInfo[i][level] - step2.before[i].kills[level];
      }
      const ev = { score: p2.score - step2.before[i].score, kills, deaths: step2.deaths[i], shots: step2.shots[i] };
      if (this.ruleState != null && this.classicRules.stillLimit != null) ev.stillDeaths = this.ruleState.stillDeaths[i] - step2.ruleDeaths[i].still;
      if (this.ruleState != null && this.classicRules.powerUpsHurt) ev.pickupDeaths = this.ruleState.pickupDeaths[i] - step2.ruleDeaths[i].pickup;
      return ev;
    });
    const reward = step2.agents.reduce((sum, slot) => sum + events[slot].score, 0);
    return {
      observation: this.observe(),
      reward,
      terminated: this.result != null && this.result !== "timeout",
      truncated: this.result === "timeout",
      info: { ticks: step2.ticks, events, result: this.result }
    };
  }
  /** Mirrors the LAN host's applyRemote: hold exactly the requested keys for the coming ticks. */
  applyAction(slot, action) {
    if (action == null || typeof action !== "object") {
      throw new Error(`action must be an object like {"move": "up", "fire": true}, got ${JSON.stringify(action)}`);
    }
    const move = action.move ?? "stop";
    if (!MOVES.includes(move)) {
      throw new Error(`unknown move ${JSON.stringify(move)}; use up, down, left, right or stop`);
    }
    this.driveGoals.delete(slot);
    if (action.face != null && !DIRECTIONS7.includes(action.face)) {
      throw new Error(`unknown face ${JSON.stringify(action.face)}; use up, down, left or right`);
    }
    let thenFace = false;
    if (action.distance != null) {
      if (typeof action.distance !== "number" || !Number.isFinite(action.distance) || action.distance <= 0) {
        throw new Error(`distance must be a positive number of px, got ${JSON.stringify(action.distance)}`);
      }
      if (move !== "stop") {
        thenFace = action.face != null;
        this.driveGoals.set(slot, {
          direction: move,
          distance: action.distance,
          tankId: null,
          target: 0,
          face: action.face ?? null,
          fire: action.fire === true,
          last: null,
          stuck: 0
        });
      }
    }
    if (action.face != null && move === "stop") this.faceTaps.set(slot, action.face);
    const control = agentControl(slot);
    for (const direction of DIRECTIONS7) {
      const code = control[direction];
      if (move === direction) {
        if (!this.input.isDown(code)) this.input.keyDown(code);
      } else {
        this.input.keyUp(code);
      }
    }
    this.input.keyUp(control.fire);
    this.firedThisAction[slot] = false;
    if (action.fire === true && !thenFace) this.pressFire(slot);
  }
  /**
   * Press a player's fire key, unless the limited-bullets rule leaves it none. The game counts a press made since the last
   * tick as well as a held key (InputManager.consumeFire), so a press with no bullets left must not happen at all.
   */
  pressFire(slot) {
    if (this.ammo != null && this.ammo[slot] <= 0) return;
    if (this.fireOnce && this.firedThisAction[slot]) return;
    this.input.keyDown(agentControl(slot).fire);
  }
  /**
   * Before a tick: let go of the drive key of each player whose tank has come within half a tick's
   * travel of its target. Checked every tick, so how a caller splits ticks into steps doesn't matter.
   * A goal that ends in a turn (`face`) also ends when the tank has been blocked for 2 ticks; the turn
   * key is then tapped for one tick and, if the action fired, the fire key pressed.
   */
  releaseReachedGoals() {
    for (const [slot, direction] of this.lateTaps) this.input.keyUp(agentControl(slot)[direction]);
    this.lateTaps.clear();
    for (const [slot, goal] of this.driveGoals) {
      const tank2 = this.playerTank(slot);
      if (tank2 == null) continue;
      const { axis, delta } = getDirectionInfo(goal.direction);
      if (goal.tankId !== tank2.tankId) {
        goal.tankId = tank2.tankId;
        goal.target = tank2[axis] + delta * goal.distance;
        goal.last = null;
        goal.stuck = 0;
      }
      if (tank2.direction !== goal.direction) continue;
      if (goal.face != null) {
        goal.stuck = goal.last === tank2[axis] ? goal.stuck + 1 : 0;
        goal.last = tank2[axis];
      }
      const reached = (goal.target - tank2[axis]) * delta < moveSpeed(tank2) * STEP_MS / 2;
      if (!reached && !(goal.face != null && goal.stuck >= 2)) continue;
      const control = agentControl(slot);
      this.input.keyUp(control[goal.direction]);
      this.driveGoals.delete(slot);
      if (goal.face == null) continue;
      if (tank2.direction !== goal.face) {
        this.input.keyDown(control[goal.face]);
        this.lateTaps.set(slot, goal.face);
      }
      if (goal.fire) this.pressFire(slot);
    }
  }
  tick() {
    this.session.step(STEP_MS, this.input);
    this.input.endTick();
    if ((this.versus || this.ammo != null) && this.session.scene != null) {
      this.pilots.forEach((_, i) => {
        const tank2 = this.playerTank(i);
        if (tank2 != null) this.owners.set(tank2.tankId, i);
      });
    }
  }
  /**
   * Player tanks keep the slot's color for their whole life, which identifies the slot. An arena game has more tanks than
   * colors, so there the scene says which tank is whose.
   */
  playerTank(slot) {
    const scene = this.session.scene;
    if (this.arena != null) {
      const tank2 = scene.players[slot].tank;
      return tank2 != null && tank2.alive ? tank2 : void 0;
    }
    return scene.tanks.find((t) => t.side === "player" && t.alive && t.color === COLORS[slot]);
  }
  allSpawned() {
    const session = this.session;
    return session.phase === "playing" && session.scene != null && this.pilots.every((_, i) => session.scene.controllable(i));
  }
  battleTick() {
    return Math.round(this.session.scene.time / STEP_MS);
  }
  observe() {
    const session = this.session;
    const scene = session.scene;
    const snapshot = session.snapshot();
    const sceneSnapshot = snapshot.scene;
    const live = new Map(scene.tanks.map((tank2) => [tank2.tankId, tank2]));
    const tanks = sceneSnapshot.tanks.map((t) => {
      const tank2 = live.get(t.id);
      const active = scene.bullets.filter((b) => b.tankId === t.id && !b.dead).length;
      const slot = sceneSnapshot.slots.findIndex((s) => s.tankId === t.id);
      const observed = {
        ...t,
        player: slot === -1 ? null : slot,
        cooldown: round2(Math.max(0, tank2.cooldown)),
        fireReady: tank2.cooldown <= 0 && active < bulletLimit(tank2) && !(slot !== -1 && this.ammo != null && this.ammo[slot] <= 0),
        moving: this.moved.has(t.id)
      };
      if (this.versus || this.arena != null) {
      } else if (tank2.side === "player") {
        observed.sight = playerSight(scene.map, scene.tanks, tank2);
        observed.threats = threatsTo(scene.map, scene.tanks, scene.bullets, tank2, STEP_MS);
        observed.shots = shotSpots(scene.map, scene.tanks, tank2, STEP_MS);
        observed.drives = driveViews(scene.map, scene.tanks, tank2);
        if (!this.classicRules.powerUpsHurt) observed.pickups = pickupRoutes(scene.map, tank2, scene.powerUps, STEP_MS);
        if (scene.map.eagle != null && !scene.map.eagleBroken) {
          observed.guards = eagleWallDamaged(scene.map) ? guardPosts(scene.map, tank2, STEP_MS) : [];
        }
      } else {
        observed.aim = enemyAim(scene.map, scene.tanks, tank2, STEP_MS, scene.bullets);
      }
      return observed;
    });
    const speeds = new Map(scene.bullets.map((b) => [b.bulletId, b.speed]));
    const bullets = sceneSnapshot.bullets.map((b) => ({
      ...b,
      speed: speeds.get(b.id) ?? 0
    }));
    const players = snapshot.players.map((p2, i) => {
      const player = {
        pilot: this.pilots[i],
        lives: p2.lives,
        score: p2.score,
        state: sceneSnapshot.slots[i].state,
        tankId: sceneSnapshot.slots[i].tankId,
        kills: { ...scene.killInfo[i] }
      };
      if (this.ammo != null && this.pilots[i] === "agent") player.bulletsLeft = this.ammo[i];
      if (this.classicRules.stillLimit != null) player.stillFrames = player.state === "alive" ? this.ruleState?.still[i] ?? 0 : 0;
      if (player.state !== "alive") {
        const died = this.diedAt[i];
        const total = (player.state === "respawning" ? BIG_EXPLOSION_DURATION : 0) + FLICKER_DURATION;
        const reappearIn = player.state === "spawning" ? null : player.state === "respawning" && player.lives > 0 && died != null ? round2(Math.max(0, died + total - scene.time)) : null;
        const spawn = this.arena != null ? session.players[i].spawnPos : this.versus ? VERSUS_SPAWNS[i] : SPAWNS[i];
        player.spawn = {
          ...spawn,
          reappearIn,
          sight: spawnSight(scene.map, scene.tanks, spawn),
          aimedBy: aimsAtSpawn(scene.map, scene.tanks, spawn)
        };
      }
      return player;
    });
    const observation = {
      stage: snapshot.stageName,
      tick: this.battleTick(),
      status: sceneSnapshot.status,
      loseReason: sceneSnapshot.loseReason,
      remainingBots: sceneSnapshot.remainingBots,
      // The scene's own queue: spawnBot() takes from the front, in the stage file's order.
      nextBots: [...scene.remainingBots],
      botsFrozen: sceneSnapshot.botsFrozen,
      players,
      tanks,
      bullets,
      powerUps: sceneSnapshot.powerUps,
      spawning: sceneSnapshot.spawning,
      eagle: sceneSnapshot.eagle,
      ...this.versus && this.versusGame === "duel" ? { topEagle: { x: TOP_EAGLE.x, y: TOP_EAGLE.y, broken: this.topEagleHit } } : {},
      ...this.versus && this.versusGame === "collect" ? { collected: collectedCounts(scene), nextPair: Math.max(0, Math.round(COLLECT_PAIR_MS - (scene.time - this.lastPairAt))) } : {},
      ...this.arenaState != null ? {
        arena: {
          teams: this.arenaState.teams,
          kills: this.arenaState.kills.map((row) => [...row]),
          deaths: [...this.arenaState.deaths],
          freezes: [...this.arenaState.freezes],
          lives: players.map((p2) => p2.lives)
        }
      } : {},
      terrain: sceneSnapshot.terrain
    };
    if (this.classicRules.stillLimit != null) observation.stillLimit = this.classicRules.stillLimit;
    if (this.classicRules.powerUpsHurt) observation.powerUpsHurt = true;
    if (this.armorPair != null) {
      observation.armorPair = this.armorPair;
      observation.armorPairKills = [...scene.armorPairKills];
    }
    if (this.eagleOpen != null) observation.eagleOpen = [...this.eagleOpen];
    if (this.withText) observation.text = textView(this.relabel(snapshot));
    if (this.arenaState != null && this.arena.views !== false) {
      observation.views = this.pilots.map((_, v) => arenaView(observation, scene, v, this.arenaState, STEP_MS));
    }
    if (this.versus) {
      const broken = [scene.map.eagleBroken, this.topEagleHit];
      observation.views = [0, 1].map((v) => versusView(observation, scene, v, this.owners, broken, STEP_MS, this.versusGame, this.baseRoutes, this.hitTimes, this.mirrored));
    }
    return observation;
  }
  /** textView prints the engine's pilot names; show "agent" rather than "human" for agent slots. */
  relabel(snapshot) {
    return {
      ...snapshot,
      players: snapshot.players.map((p2, i) => ({
        ...p2,
        pilot: this.pilots[i]
      }))
    };
  }
};

// ../results/2026-11-06-search-players/tools/clone.ts
function deepCopy(root, shared) {
  const seen = /* @__PURE__ */ new Map();
  const walk = (v) => {
    if (v === null) return v;
    const type = typeof v;
    if (type !== "object" && type !== "function") return v;
    if (shared?.has(v)) return v;
    const had = seen.get(v);
    if (had !== void 0) return had;
    if (type === "function") {
      if (typeof v.state !== "number") return v;
      const r = seededRandom(0);
      r.state = v.state;
      seen.set(v, r);
      return r;
    }
    if (Array.isArray(v)) {
      const out3 = new Array(v.length);
      seen.set(v, out3);
      for (let i = 0; i < v.length; i += 1) out3[i] = walk(v[i]);
      return out3;
    }
    if (v instanceof Map) {
      const out3 = /* @__PURE__ */ new Map();
      seen.set(v, out3);
      for (const [k, x] of v) out3.set(walk(k), walk(x));
      return out3;
    }
    if (v instanceof Set) {
      const out3 = /* @__PURE__ */ new Set();
      seen.set(v, out3);
      for (const x of v) out3.add(walk(x));
      return out3;
    }
    if (ArrayBuffer.isView(v)) {
      const out3 = v.slice();
      seen.set(v, out3);
      return out3;
    }
    const out2 = Object.create(Object.getPrototypeOf(v));
    seen.set(v, out2);
    for (const key of Object.keys(v)) out2[key] = walk(v[key]);
    return out2;
  };
  return walk(root);
}

// ../results/2026-11-06-search-players/tools/game.ts
var CELL = 8;
var TICKS = 30;
var MAX_TICKS = 180 * 60;
var DIRS = ["up", "down", "left", "right"];
var TOTAL_BOTS = 20;
function candidates() {
  const out2 = [{ move: "stop", fire: false }, { move: "stop", fire: true }];
  for (const d of DIRS) {
    out2.push({ move: "stop", face: d, fire: true }, { move: "stop", face: d, fire: false }, { move: d, fire: true }, { move: d, fire: false });
    for (const cells of [1, 2]) {
      out2.push({ move: d, fire: true, distance: cells * CELL });
      for (const e2 of DIRS) if (e2 !== d) out2.push({ move: d, fire: true, distance: cells * CELL, face: e2 });
    }
  }
  return out2;
}
var CANDIDATES = candidates();
var foes = (env2) => env2.session.scene.tanks.filter((t) => t.side !== "player" && t.alive);
var cellsApart = (a, b) => (Math.abs(a.x - b.x) + Math.abs(a.y - b.y)) / CELL;
function destroyed(env2) {
  const scene = env2.session.scene;
  return TOTAL_BOTS - scene.remainingBots.length - foes(env2).length - scene.flickers.filter((f) => f.tank.side !== "player").length;
}
function mix(a, b, c, d) {
  let h = 2166136261;
  for (const x of [a, b, c, d]) h = Math.imul(h ^ x, 16777619) >>> 0;
  return h;
}
function forgetRoutes(env2) {
  const brains = env2.session.scene.brains;
  for (const [id, brain] of brains) brains.set(id, new brain.constructor());
}

// ../results/2026-11-18-coordination-control/tools/team_search_pair.ts
var LEVELS = ["basic", "fast", "power", "armor"];
var SLOTS = [0, 1];
var PAIR = 0;
var OPEN = [];
function newTeamGame(stage2, seed2) {
  const env2 = new BattleCityEnv();
  env2.reset({
    stage: stage2,
    seed: seed2,
    players: ["agent", "agent"],
    ticksPerStep: TICKS,
    maxTicks: MAX_TICKS,
    text: false,
    ...PAIR > 0 ? { armorPair: PAIR } : {},
    ...OPEN.length > 0 ? { eagleOpen: OPEN } : {}
  });
  if ((env2.session.scene.armorPairFrames ?? 0) !== PAIR) throw new Error("the armor rule is not on the scene as asked");
  if ((env2.session.scene.map.eagleOpenRects?.length ?? 0) !== OPEN.length) throw new Error("the eagle's open wall is not on the map as asked");
  env2.lost = [0, 0];
  return env2;
}
var HOLD = false;
function holdFire(env2, slot, action) {
  if (!HOLD || !action.fire) return action;
  const tank2 = tankOf(env2, slot);
  if (tank2 == null) return action;
  const ways = /* @__PURE__ */ new Set([tank2.direction]);
  if (action.face != null) ways.add(action.face);
  if (action.move !== "stop") ways.add(action.move);
  const scene = env2.session.scene;
  const sight = playerSight(scene.map, scene.tanks, tank2);
  for (const way of ways) if (sight[way].kind === "player" && sight[way].bricks === 0) return { ...action, fire: false };
  return action;
}
function step(env2, actions, ticks) {
  env2.beginStep(HOLD ? actions.map((a, slot) => holdFire(env2, slot, a)) : actions, ticks);
  while (!env2.advance()) ;
  env2.lost[0] += env2.pending.deaths[0];
  env2.lost[1] += env2.pending.deaths[1];
  env2.pending = null;
}
function tankOf(env2, slot) {
  const tank2 = env2.session.scene.players[slot].tank;
  return tank2 != null && tank2.alive ? tank2 : null;
}
var killsOf = (env2, slot) => Object.values(env2.session.scene.killInfo[slot]).reduce((a, b) => a + b, 0);
function teamValue(env2, w2) {
  let v = w2.kill * destroyed(env2) - w2.life * (env2.lost[0] + env2.lost[1]);
  if (env2.result === "won") return v + w2.end;
  if (env2.result === "eagle" || env2.result === "dead") return v - w2.end;
  const enemies = foes(env2);
  for (const slot of SLOTS) {
    const tank2 = tankOf(env2, slot);
    if (tank2 == null) continue;
    v += w2.level * LEVELS.indexOf(tank2.level);
    if (enemies.length > 0) v -= w2.near * Math.min(...enemies.map((e2) => cellsApart(tank2, e2)));
  }
  const eagle = env2.session.scene.map.eagle;
  if (eagle != null) for (const e2 of enemies) v -= w2.guard * Math.max(0, w2.guardCells - cellsApart(e2, eagle));
  return v;
}
function hunterOf(env2, slot) {
  const tank2 = tankOf(env2, slot);
  if (tank2 == null) return { move: "stop", fire: true };
  let best = null;
  let nearest2 = null;
  for (const e2 of foes(env2)) {
    const dx2 = e2.x - tank2.x, dy2 = e2.y - tank2.y, d = Math.abs(dx2) + Math.abs(dy2);
    if (nearest2 == null || d < Math.abs(nearest2.x - tank2.x) + Math.abs(nearest2.y - tank2.y)) nearest2 = e2;
    if ((Math.abs(dx2) < 14 || Math.abs(dy2) < 14) && (best == null || d < best.d)) {
      best = { d, dir: Math.abs(dx2) < 14 ? dy2 < 0 ? "up" : "down" : dx2 < 0 ? "left" : "right" };
    }
  }
  if (best != null) return tank2.direction === best.dir ? { move: "stop", fire: true } : { move: "stop", face: best.dir, fire: true };
  if (nearest2 == null) return { move: "stop", fire: true };
  const dx = nearest2.x - tank2.x, dy = nearest2.y - tank2.y;
  return { move: Math.abs(dx) > Math.abs(dy) ? dx < 0 ? "left" : "right" : dy < 0 ? "up" : "down", fire: true };
}
function future(env2, stage2, seed2, turn, j) {
  const copy = deepCopy(env2);
  const random = copy.session.scene.options.random;
  if (copy.session.options.random !== random) throw new Error("two random streams in the copy");
  random.state = mix(stage2, seed2, turn, j);
  forgetRoutes(copy);
  return copy;
}
function rollout(copy, first, h, w2) {
  step(copy, first(copy), TICKS);
  for (let n = 1; n < h && copy.result == null; n += 1) step(copy, [hunterOf(copy, 0), hunterOf(copy, 1)], TICKS);
  return teamValue(copy, w2);
}
function play(arm2, stage2, seed2, k, h, m, maxTurns, w2) {
  const env2 = newTeamGame(stage2, seed2);
  const s = Number(stage2);
  const answers2 = [[], []];
  const held2 = [0, 0];
  const heldAt2 = [[], []];
  let differs2 = 0;
  let turn = 0;
  for (; env2.result == null && turn < maxTurns; turn += 1) {
    const totals = SLOTS.map((slot) => CANDIDATES.map((candidate) => {
      let total = 0;
      for (let j = 0; j < k; j += 1) {
        total += rollout(future(env2, s, seed2, turn, j), (c) => slot === 0 ? [candidate, hunterOf(c, 1)] : [hunterOf(c, 0), candidate], h, w2);
      }
      return total;
    }));
    const ranked = totals.map((t) => t.map((v, i) => i).sort((a, b) => t[b] - t[a] || a - b));
    let pick = [ranked[0][0], ranked[1][0]];
    if (arm2 === "joint") {
      let bestV = -Infinity;
      for (const a of ranked[0].slice(0, m)) {
        for (const b of ranked[1].slice(0, m)) {
          let total = 0;
          for (let j = 0; j < k; j += 1) total += rollout(future(env2, s, seed2, turn, j), () => [CANDIDATES[a], CANDIDATES[b]], h, w2);
          if (total > bestV) {
            bestV = total;
            pick = [a, b];
          }
        }
      }
      differs2 += pick[0] !== ranked[0][0] || pick[1] !== ranked[1][0] ? 1 : 0;
    }
    const played = SLOTS.map((slot) => holdFire(env2, slot, CANDIDATES[pick[slot]]));
    for (const slot of SLOTS) {
      if (played[slot].fire !== CANDIDATES[pick[slot]].fire) {
        held2[slot] += 1;
        heldAt2[slot].push(turn + 1);
      }
    }
    step(env2, played, TICKS);
    answers2[0].push(played[0]);
    answers2[1].push(played[1]);
  }
  return { env: env2, answers: answers2, differs: differs2, held: held2, heldAt: heldAt2, turns: turn };
}
var [arm, stage, seedText, out, ...rest] = process.argv.slice(2);
if (arm !== "separate" && arm !== "joint") throw new Error(`unknown arm ${arm}; use separate or joint`);
var seed = Number(seedText);
var p = { k: 3, h: 6, m: 8, turns: Infinity, hold: 0, pair: 0, kill: 1e3, life: 400, end: 2e4, level: 60, near: 6, guard: 8, guardCells: 10 };
for (const kv of rest) {
  const [key, val] = kv.split("=");
  if (key === "open") {
    OPEN = val.split(",").filter((s) => s.length > 0);
    continue;
  }
  if (!(key in p)) throw new Error(`unknown setting ${key}`);
  p[key] = Number(val);
}
var w = { kill: p.kill, life: p.life, end: p.end, level: p.level, near: p.near, guard: p.guard, guardCells: p.guardCells };
if (p.hold !== 0 && p.hold !== 1) throw new Error("hold must be 0 or 1");
HOLD = p.hold === 1;
if (!Number.isInteger(p.pair) || p.pair < 0) throw new Error("pair must be a whole number of frames, 0 for off");
PAIR = p.pair;
var started = performance.now();
var { env, answers, differs, held, heldAt, turns } = play(arm, stage, seed, p.k, p.h, p.m, p.turns, w);
appendFileSync(out, JSON.stringify({
  player: `search-team-${arm}${HOLD ? "-hold" : ""}${PAIR > 0 ? `-pair${PAIR}` : ""}${OPEN.length > 0 ? `-open-${OPEN.join("-")}` : ""}`,
  arm,
  settings: { ...p, turns: Number.isFinite(p.turns) ? p.turns : null },
  stage: Number(stage),
  seed,
  result: env.result,
  kills: SLOTS.map((slot) => killsOf(env, slot)),
  destroyed: destroyed(env),
  lives_lost: env.lost,
  turns,
  armor_pair: PAIR > 0 ? PAIR : null,
  eagle_open: OPEN.length > 0 ? OPEN : null,
  armor_kills: SLOTS.map((slot) => env.session.scene.killInfo[slot].armor ?? 0),
  armor_left: env.session.scene.tanks.filter((t) => t.side === "bot" && t.alive && t.level === "armor").length,
  armor_pair_kills: PAIR > 0 ? env.session.scene.armorPairKills : null,
  joint_differs: arm === "joint" ? differs : null,
  held,
  held_at: heldAt,
  wall_s: Math.round((performance.now() - started) / 1e3),
  answers
}) + "\n");
export {
  newTeamGame
};
